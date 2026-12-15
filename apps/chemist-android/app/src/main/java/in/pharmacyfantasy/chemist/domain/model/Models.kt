package `in`.pharmacyfantasy.chemist.domain.model

data class User(
    val id: String,
    val fullName: String,
    val role: String,
    val email: String? = null,
    val phone: String? = null,
    val isActive: Boolean = true,
)

data class AuthSession(
    val accessToken: String,
    val refreshToken: String? = null,
    val tokenType: String = "Bearer",
    val user: User,
)

data class Product(
    val id: String,
    val name: String,
    val composition: String? = null,
    val manufacturer: String? = null,
    val packSize: String,
    val hsnCode: String? = null,
    val category: String? = null,
    val mrp: String? = null,
    val availability: String, // "IN_STOCK" | "LOW_STOCK" | "OUT_OF_STOCK" (never exact stock/cost)
)

data class CartItem(
    val product: Product,
    val quantity: Int,
)

data class Order(
    val id: String,
    val orderNumber: String,
    val status: String,
    val netAmount: String,
    val placedAt: String,
    val confirmedAt: String? = null,
)

data class Invoice(
    val id: String,
    val invoiceNumber: String,
    val orderId: String,
    val invoiceDate: String,
    val taxableValue: String,
    val totalTax: String,
    val grandTotal: String,
    val isPosted: Boolean,
)
