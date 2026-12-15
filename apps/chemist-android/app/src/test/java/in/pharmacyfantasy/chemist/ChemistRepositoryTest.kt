package `in`.pharmacyfantasy.chemist

import `in`.pharmacyfantasy.chemist.data.local.InMemoryTokenStore
import `in`.pharmacyfantasy.chemist.data.remote.GraphQLClient
import `in`.pharmacyfantasy.chemist.data.repository.ChemistRepository
import `in`.pharmacyfantasy.chemist.domain.model.CartItem
import `in`.pharmacyfantasy.chemist.domain.model.Product
import kotlinx.coroutines.test.runTest
import okhttp3.mockwebserver.MockResponse
import okhttp3.mockwebserver.MockWebServer
import org.junit.After
import org.junit.Assert.assertEquals
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Before
import org.junit.Test

class ChemistRepositoryTest {
    private lateinit var server: MockWebServer
    private lateinit var tokenStore: InMemoryTokenStore
    private lateinit var repository: ChemistRepository

    @Before
    fun setUp() {
        server = MockWebServer()
        server.start()
        tokenStore = InMemoryTokenStore()
        val client = GraphQLClient(server.url("/graphql").toString(), tokenStore)
        repository = ChemistRepository(client, tokenStore)
    }

    @After
    fun tearDown() {
        server.shutdown()
    }

    @Test
    fun loginSavesTokensAndReturnsSession() = runTest {
        server.enqueue(
            MockResponse().setBody(
                """
                {
                  "data": {
                    "login": {
                      "__typename": "AuthPayload",
                      "accessToken": "acc-123",
                      "refreshToken": "ref-456",
                      "tokenType": "Bearer",
                      "user": {
                        "id": "u-1",
                        "fullName": "Cheap Medical Stores",
                        "role": "SHOPKEEPER",
                        "email": "chemist@example.com",
                        "phone": "9876543210",
                        "isActive": true
                      }
                    }
                  }
                }
                """.trimIndent()
            )
        )

        val result = repository.login("chemist@example.com", "strong-password-123")
        assertTrue(result.isSuccess)
        assertEquals("acc-123", tokenStore.getAccessToken())
        assertEquals("ref-456", tokenStore.getRefreshToken())
        assertEquals("SHOPKEEPER", result.getOrThrow().user.role)

        repository.logout()
        assertNull(tokenStore.getAccessToken())
    }

    @Test
    fun productsSearchSendsBearerTokenAndParsesAvailabilityOnly() = runTest {
        tokenStore.saveTokens("acc-123", null)
        server.enqueue(
            MockResponse().setBody(
                """
                {
                  "data": {
                    "products": [
                      {
                        "id": "p-1",
                        "name": "Azithral 500",
                        "composition": "Azithromycin",
                        "manufacturer": "Alembic",
                        "packSize": "5S",
                        "hsnCode": "3004",
                        "category": "Antibiotic",
                        "mrp": "126.73",
                        "availability": "IN_STOCK"
                      }
                    ]
                  }
                }
                """.trimIndent()
            )
        )

        val result = repository.products(search = "Azithral")
        assertTrue(result.isSuccess)
        val products = result.getOrThrow()
        assertEquals(1, products.size)
        assertEquals("IN_STOCK", products[0].availability)

        val recorded = server.takeRequest()
        assertEquals("Bearer acc-123", recorded.getHeader("Authorization"))
    }

    @Test
    fun placeOrderRejectsEmptyCartAndHandlesUnauthorizedHttpError() = runTest {
        val emptyResult = repository.placeOrder(emptyList())
        assertTrue(emptyResult.isFailure)

        server.enqueue(MockResponse().setResponseCode(401).setBody("Unauthorized"))
        val product = Product(id = "p-1", name = "Azithral 500", packSize = "5S", availability = "IN_STOCK")
        val orderResult = repository.placeOrder(listOf(CartItem(product = product, quantity = 2)))
        assertTrue(orderResult.isFailure)
    }
}
