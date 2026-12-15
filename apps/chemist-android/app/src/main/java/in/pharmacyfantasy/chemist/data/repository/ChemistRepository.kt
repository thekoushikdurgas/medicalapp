package `in`.pharmacyfantasy.chemist.data.repository

import `in`.pharmacyfantasy.chemist.data.local.TokenStore
import `in`.pharmacyfantasy.chemist.data.remote.GraphQLClient
import `in`.pharmacyfantasy.chemist.data.remote.GraphQLException
import `in`.pharmacyfantasy.chemist.domain.model.AuthSession
import `in`.pharmacyfantasy.chemist.domain.model.CartItem
import `in`.pharmacyfantasy.chemist.domain.model.Invoice
import `in`.pharmacyfantasy.chemist.domain.model.Order
import `in`.pharmacyfantasy.chemist.domain.model.Product
import `in`.pharmacyfantasy.chemist.domain.model.User
import org.json.JSONArray
import org.json.JSONObject
import java.util.UUID

class ChemistRepository(
    private val client: GraphQLClient,
    private val tokenStore: TokenStore,
) {
    suspend fun login(identifier: String, password: String): Result<AuthSession> = runCatching {
        val query = """
            mutation Login(${'$'}identifier: String!, ${'$'}password: String!) {
              login(identifier: ${'$'}identifier, password: ${'$'}password) {
                __typename
                ... on AuthPayload {
                  accessToken
                  refreshToken
                  tokenType
                  user { id fullName role email phone isActive }
                }
                ... on AuthErrorType { code message }
              }
            }
        """.trimIndent()
        val vars = JSONObject()
            .put("identifier", identifier.trim())
            .put("password", password)
        val data = client.execute(query, vars)
        val payload = data.getJSONObject("login")
        if (payload.optString("__typename") == "AuthErrorType") {
            throw GraphQLException(
                payload.optString("message", "Authentication failed"),
                code = payload.optString("code", "AUTH_ERROR"),
            )
        }
        val accessToken = payload.getString("accessToken")
        val refreshToken = payload.optString("refreshToken").takeIf { it.isNotBlank() }
        val userJson = payload.getJSONObject("user")
        val user = parseUser(userJson)
        tokenStore.saveTokens(accessToken, refreshToken)
        AuthSession(
            accessToken = accessToken,
            refreshToken = refreshToken,
            tokenType = payload.optString("tokenType", "Bearer"),
            user = user,
        )
    }

    suspend fun registerShopkeeper(
        fullName: String,
        phone: String,
        password: String,
        shopName: String,
        shopAddress: String,
        email: String? = null,
        gstin: String? = null,
        drugLicenseNo: String? = null,
        area: String? = null,
    ): Result<String> = runCatching {
        val query = """
            mutation RegisterShopkeeper(
              ${'$'}fullName: String!, ${'$'}phone: String!, ${'$'}password: String!,
              ${'$'}shopName: String!, ${'$'}shopAddress: String!,
              ${'$'}email: String, ${'$'}gstin: String, ${'$'}drugLicenseNo: String, ${'$'}area: String
            ) {
              registerShopkeeper(
                fullName: ${'$'}fullName, phone: ${'$'}phone, password: ${'$'}password,
                shopName: ${'$'}shopName, shopAddress: ${'$'}shopAddress,
                email: ${'$'}email, gstin: ${'$'}gstin, drugLicenseNo: ${'$'}drugLicenseNo, area: ${'$'}area
              ) {
                __typename
                ... on MessagePayload { message }
                ... on AuthErrorType { code message }
              }
            }
        """.trimIndent()
        val vars = JSONObject()
            .put("fullName", fullName.trim())
            .put("phone", phone.trim())
            .put("password", password)
            .put("shopName", shopName.trim())
            .put("shopAddress", shopAddress.trim())
            .put("email", email?.trim()?.takeIf { it.isNotEmpty() } ?: JSONObject.NULL)
            .put("gstin", gstin?.trim()?.takeIf { it.isNotEmpty() } ?: JSONObject.NULL)
            .put("drugLicenseNo", drugLicenseNo?.trim()?.takeIf { it.isNotEmpty() } ?: JSONObject.NULL)
            .put("area", area?.trim()?.takeIf { it.isNotEmpty() } ?: JSONObject.NULL)
        val data = client.execute(query, vars)
        val payload = data.getJSONObject("registerShopkeeper")
        if (payload.optString("__typename") == "AuthErrorType") {
            throw GraphQLException(
                payload.optString("message", "Registration failed"),
                code = payload.optString("code", "REGISTRATION_ERROR"),
            )
        }
        payload.getString("message")
    }

    suspend fun me(): Result<User> = runCatching {
        val query = """
            query Me {
              me {
                __typename
                ... on UserType { id fullName role email phone isActive }
                ... on AuthErrorType { code message }
              }
            }
        """.trimIndent()
        val data = client.execute(query)
        val payload = data.getJSONObject("me")
        if (payload.optString("__typename") == "AuthErrorType") {
            throw GraphQLException(
                payload.optString("message", "Authentication required"),
                code = payload.optString("code", "UNAUTHORIZED"),
            )
        }
        parseUser(payload)
    }

    suspend fun products(
        search: String? = null,
        category: String? = null,
        page: Int = 1,
        perPage: Int = 20,
    ): Result<List<Product>> = runCatching {
        val query = """
            query Products(${'$'}search: String, ${'$'}category: String, ${'$'}page: Int, ${'$'}perPage: Int) {
              products(search: ${'$'}search, category: ${'$'}category, page: ${'$'}page, perPage: ${'$'}perPage) {
                id name composition manufacturer packSize hsnCode category mrp availability
              }
            }
        """.trimIndent()
        val vars = JSONObject()
            .put("search", search?.trim()?.takeIf { it.isNotEmpty() } ?: JSONObject.NULL)
            .put("category", category?.trim()?.takeIf { it.isNotEmpty() } ?: JSONObject.NULL)
            .put("page", page)
            .put("perPage", perPage)
        val data = client.execute(query, vars)
        val arr = data.optJSONArray("products") ?: JSONArray()
        List(arr.length()) { idx ->
            val obj = arr.getJSONObject(idx)
            Product(
                id = obj.getString("id"),
                name = obj.getString("name"),
                composition = obj.optString("composition").takeIf { it.isNotBlank() && it != "null" },
                manufacturer = obj.optString("manufacturer").takeIf { it.isNotBlank() && it != "null" },
                packSize = obj.getString("packSize"),
                hsnCode = obj.optString("hsnCode").takeIf { it.isNotBlank() && it != "null" },
                category = obj.optString("category").takeIf { it.isNotBlank() && it != "null" },
                mrp = obj.optString("mrp").takeIf { it.isNotBlank() && it != "null" },
                availability = obj.getString("availability"),
            )
        }
    }

    suspend fun orders(): Result<List<Order>> = runCatching {
        val query = """
            query Orders {
              orders { id orderNumber status netAmount placedAt confirmedAt }
            }
        """.trimIndent()
        val data = client.execute(query)
        val arr = data.optJSONArray("orders") ?: JSONArray()
        List(arr.length()) { idx ->
            val obj = arr.getJSONObject(idx)
            Order(
                id = obj.getString("id"),
                orderNumber = obj.getString("orderNumber"),
                status = obj.getString("status"),
                netAmount = obj.getString("netAmount"),
                placedAt = obj.getString("placedAt"),
                confirmedAt = obj.optString("confirmedAt").takeIf { it.isNotBlank() && it != "null" },
            )
        }
    }

    suspend fun placeOrder(
        items: List<CartItem>,
        remarks: String? = null,
        idempotencyKey: String = UUID.randomUUID().toString(),
    ): Result<Order> = runCatching {
        require(items.isNotEmpty()) { "Cart cannot be empty" }
        val query = """
            mutation PlaceOrder(${'$'}items: [OrderItemInput!]!, ${'$'}remarks: String, ${'$'}idempotencyKey: String) {
              placeOrder(items: ${'$'}items, remarks: ${'$'}remarks, idempotencyKey: ${'$'}idempotencyKey) {
                __typename
                ... on OrderType { id orderNumber status netAmount placedAt confirmedAt }
                ... on OrderErrorType { code message }
              }
            }
        """.trimIndent()
        val itemsArray = JSONArray().apply {
            items.forEach { item ->
                put(
                    JSONObject()
                        .put("productId", item.product.id)
                        .put("quantity", item.quantity)
                )
            }
        }
        val vars = JSONObject()
            .put("items", itemsArray)
            .put("remarks", remarks?.trim()?.takeIf { it.isNotEmpty() } ?: JSONObject.NULL)
            .put("idempotencyKey", idempotencyKey)
        val data = client.execute(query, vars)
        val payload = data.getJSONObject("placeOrder")
        if (payload.optString("__typename") == "OrderErrorType") {
            throw GraphQLException(
                payload.optString("message", "Order placement failed"),
                code = payload.optString("code", "ORDER_ERROR"),
            )
        }
        Order(
            id = payload.getString("id"),
            orderNumber = payload.getString("orderNumber"),
            status = payload.getString("status"),
            netAmount = payload.getString("netAmount"),
            placedAt = payload.getString("placedAt"),
            confirmedAt = payload.optString("confirmedAt").takeIf { it.isNotBlank() && it != "null" },
        )
    }

    suspend fun invoices(): Result<List<Invoice>> = runCatching {
        val query = """
            query Invoices {
              invoices { id invoiceNumber orderId invoiceDate taxableValue totalTax grandTotal isPosted }
            }
        """.trimIndent()
        val data = client.execute(query)
        val arr = data.optJSONArray("invoices") ?: JSONArray()
        List(arr.length()) { idx ->
            val obj = arr.getJSONObject(idx)
            Invoice(
                id = obj.getString("id"),
                invoiceNumber = obj.getString("invoiceNumber"),
                orderId = obj.getString("orderId"),
                invoiceDate = obj.getString("invoiceDate"),
                taxableValue = obj.getString("taxableValue"),
                totalTax = obj.getString("totalTax"),
                grandTotal = obj.getString("grandTotal"),
                isPosted = obj.getBoolean("isPosted"),
            )
        }
    }

    fun logout() {
        tokenStore.clear()
    }

    private fun parseUser(obj: JSONObject): User = User(
        id = obj.getString("id"),
        fullName = obj.getString("fullName"),
        role = obj.getString("role"),
        email = obj.optString("email").takeIf { it.isNotBlank() && it != "null" },
        phone = obj.optString("phone").takeIf { it.isNotBlank() && it != "null" },
        isActive = obj.optBoolean("isActive", true),
    )
}
