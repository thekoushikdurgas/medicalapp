from app.core.permissions import can_manage_role, can_modify_user


def test_admin_cannot_create_super_admin():
    assert can_manage_role("ADMIN", "SUPER_ADMIN") is False

def test_super_admin_can_create_all_roles():
    assert can_manage_role("SUPER_ADMIN", "SUPER_ADMIN") is True

def test_admin_cannot_modify_super_admin():
    assert can_modify_user("ADMIN", "SUPER_ADMIN") is False

def test_warehouse_cannot_manage_users():
    assert can_manage_role("WAREHOUSE", "SHOPKEEPER") is False
