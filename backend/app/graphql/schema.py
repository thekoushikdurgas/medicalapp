import strawberry
from strawberry.fastapi import GraphQLRouter
from fastapi import HTTPException
from sqlalchemy import select, or_, exists
from datetime import date
from decimal import Decimal
from app.db.models import Product, User, StockBatch
from app.core.permissions import Role, require_roles
from app.graphql.context import get_context

@strawberry.type
class UserType:
    id: strawberry.ID
    full_name: str
    role: str
    email: str | None
    phone: str | None
    is_active: bool

@strawberry.type
class ProductType:
    id: strawberry.ID
    name: str
    composition: str | None
    manufacturer: str | None
    pack_size: str
    hsn_code: str | None
    category: str | None
    mrp: Decimal | None
    availability: str

@strawberry.type
class Query:
    @strawberry.field
    def health(self) -> str:
        return "ok"

    @strawberry.field
    def me(self, info) -> UserType:
        user = info.context.get("user")
        if not user:
            raise HTTPException(status_code=401, detail="Authentication required")
        return UserType(id=str(user.id), full_name=user.full_name, role=user.role.value, email=user.email, phone=user.phone, is_active=user.is_active)

    @strawberry.field
    async def products(self, info, search: str | None = None, category: str | None = None, page: int = 1, per_page: int = 20) -> list[ProductType]:
        user = info.context.get("user")
        if not user or user.role.value not in {r.value for r in Role}:
            raise HTTPException(status_code=401, detail="Authentication required")
        if page < 1 or per_page < 1 or per_page > 100:
            raise HTTPException(status_code=400, detail="Invalid pagination")
        in_stock = exists(select(StockBatch.id).where(StockBatch.product_id == Product.id, StockBatch.quantity_available > 0, StockBatch.expiry_date > date.today(), StockBatch.is_quarantined.is_(False)))
        stmt = select(Product, in_stock.label("in_stock")).where(Product.is_active.is_(True))
        if search:
            term = f"%{search.strip()}%"
            stmt = stmt.where(or_(Product.name.ilike(term), Product.composition.ilike(term), Product.manufacturer.ilike(term)))
        if category:
            stmt = stmt.where(Product.category == category)
        stmt = stmt.order_by(Product.display_priority.asc(), Product.name.asc()).offset((page-1)*per_page).limit(per_page)
        rows = (await info.context["db"].execute(stmt)).all()
        output=[]
        for p, available in rows:
            # Retail-facing stock is deliberately a coarse availability flag.
            output.append(ProductType(id=str(p.id), name=p.name, composition=p.composition, manufacturer=p.manufacturer, pack_size=p.pack_size, hsn_code=p.hsn_code, category=p.category, mrp=p.default_mrp, availability="IN_STOCK" if available else "OUT_OF_STOCK"))
        return output


@strawberry.type
class AuthPayload:
    access_token: str
    token_type: str
    user: UserType

@strawberry.type
class Mutation:
    @strawberry.mutation
    async def login(self, info, identifier: str, password: str) -> AuthPayload:
        from sqlalchemy import func
        from app.core.security import verify_password, create_access_token
        from app.db.models import User
        db = info.context["db"]
        stmt = select(User).where(or_(func.lower(User.email) == identifier.strip().lower(), User.phone == identifier.strip()))
        user = (await db.execute(stmt)).scalar_one_or_none()
        if not user or not user.is_active or not verify_password(password, user.password_hash):
            raise HTTPException(status_code=401, detail="Invalid credentials")
        token = create_access_token(user.id, user.role.value)
        return AuthPayload(access_token=token, token_type="Bearer", user=UserType(id=str(user.id), full_name=user.full_name, role=user.role.value, email=user.email, phone=user.phone, is_active=user.is_active))

    @strawberry.mutation
    async def register_shopkeeper(self, info, full_name: str, phone: str, password: str, shop_name: str, shop_address: str, email: str | None = None, gstin: str | None = None, drug_license_no: str | None = None, area: str | None = None) -> str:
        from sqlalchemy import func
        from sqlalchemy.exc import IntegrityError
        from app.core.security import hash_password
        from app.db.models import User, UserRole, ShopkeeperProfile, ShopkeeperStatus
        db = info.context["db"]
        if len(phone.strip()) < 10 or not shop_name.strip() or not shop_address.strip():
            raise HTTPException(status_code=422, detail="Valid phone, shop name and address are required")
        existing = await db.execute(select(User).where(or_(User.phone == phone.strip(), func.lower(User.email) == (email or "").strip().lower())))
        if existing.scalar_one_or_none():
            raise HTTPException(status_code=409, detail="An account with this phone or email already exists")
        user = User(full_name=full_name.strip(), phone=phone.strip(), email=email.strip().lower() if email else None, password_hash=hash_password(password), role=UserRole.SHOPKEEPER)
        db.add(user)
        await db.flush()
        db.add(ShopkeeperProfile(user_id=user.id, shop_name=shop_name.strip(), shop_address=shop_address.strip(), gstin=gstin, drug_license_no=drug_license_no, area=area, verification_status=ShopkeeperStatus.PENDING))
        try:
            await db.commit()
        except IntegrityError:
            await db.rollback()
            raise HTTPException(status_code=409, detail="Account details already exist")
        return "Registration received. Your account is pending operations verification."

schema = strawberry.Schema(query=Query, mutation=Mutation)
graphql_router = GraphQLRouter(schema, context_getter=get_context, graphiql=True)
