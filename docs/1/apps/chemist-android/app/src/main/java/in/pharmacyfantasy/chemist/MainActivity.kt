package `in`.pharmacyfantasy.chemist

import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.padding
import androidx.compose.material3.CircularProgressIndicator
import androidx.compose.material3.NavigationBar
import androidx.compose.material3.NavigationBarItem
import androidx.compose.material3.Scaffold
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import `in`.pharmacyfantasy.chemist.data.local.EncryptedTokenStore
import `in`.pharmacyfantasy.chemist.data.remote.GraphQLClient
import `in`.pharmacyfantasy.chemist.data.repository.ChemistRepository
import `in`.pharmacyfantasy.chemist.domain.model.CartItem
import `in`.pharmacyfantasy.chemist.domain.model.User
import `in`.pharmacyfantasy.chemist.ui.screens.auth.LoginScreen
import `in`.pharmacyfantasy.chemist.ui.screens.auth.PendingApprovalScreen
import `in`.pharmacyfantasy.chemist.ui.screens.auth.RegisterScreen
import `in`.pharmacyfantasy.chemist.ui.screens.catalog.CartCheckoutScreen
import `in`.pharmacyfantasy.chemist.ui.screens.catalog.CatalogScreen
import `in`.pharmacyfantasy.chemist.ui.screens.orders.InvoicesScreen
import `in`.pharmacyfantasy.chemist.ui.screens.orders.OrdersScreen
import `in`.pharmacyfantasy.chemist.ui.screens.orders.ProfileScreen
import `in`.pharmacyfantasy.chemist.ui.theme.PharmacyFantasyTheme

private enum class AuthRoute { LOGIN, REGISTER, PENDING }
private enum class AppTab(val label: String) {
    CATALOG("Catalogue"),
    CART("Cart"),
    ORDERS("Orders"),
    INVOICES("Invoices"),
    PROFILE("Profile"),
}

class MainActivity : ComponentActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        val tokenStore = EncryptedTokenStore(applicationContext)
        val graphQLClient = GraphQLClient(BuildConfig.GRAPHQL_ENDPOINT) {
            tokenStore.getAccessToken()
        }
        val repository = ChemistRepository(graphQLClient, tokenStore)

        setContent {
            PharmacyFantasyTheme {
                ChemistApp(repository = repository)
            }
        }
    }
}

@Composable
private fun ChemistApp(repository: ChemistRepository) {
    var checkingSession by remember { mutableStateOf(true) }
    var currentUser by remember { mutableStateOf<User?>(null) }
    var authRoute by remember { mutableStateOf(AuthRoute.LOGIN) }
    var pendingMessage by remember { mutableStateOf("") }
    var selectedTab by remember { mutableStateOf(AppTab.CATALOG) }
    var cartItems by remember { mutableStateOf<List<CartItem>>(emptyList()) }

    LaunchedEffect(Unit) {
        repository.me()
            .onSuccess { currentUser = it }
            .onFailure { currentUser = null }
        checkingSession = false
    }

    if (checkingSession) {
        Box(modifier = Modifier.fillMaxSize(), contentAlignment = Alignment.Center) {
            CircularProgressIndicator()
        }
        return
    }

    val user = currentUser
    if (user == null) {
        when (authRoute) {
            AuthRoute.LOGIN -> LoginScreen(
                repository = repository,
                onLoginSuccess = { session -> currentUser = session.user },
                onNavigateRegister = { authRoute = AuthRoute.REGISTER },
            )
            AuthRoute.REGISTER -> RegisterScreen(
                repository = repository,
                onRegistered = { msg ->
                    pendingMessage = msg
                    authRoute = AuthRoute.PENDING
                },
                onBackToLogin = { authRoute = AuthRoute.LOGIN },
            )
            AuthRoute.PENDING -> PendingApprovalScreen(
                message = pendingMessage,
                onBackToLogin = { authRoute = AuthRoute.LOGIN },
            )
        }
        return
    }

    Scaffold(
        bottomBar = {
            NavigationBar {
                AppTab.entries.forEach { tab ->
                    val label = if (tab == AppTab.CART && cartItems.isNotEmpty()) {
                        "${tab.label} (${cartItems.sumOf { it.quantity }})"
                    } else {
                        tab.label
                    }
                    NavigationBarItem(
                        selected = selectedTab == tab,
                        onClick = { selectedTab = tab },
                        icon = {},
                        label = { Text(label) },
                    )
                }
            }
        },
    ) { innerPadding ->
        Box(modifier = Modifier.fillMaxSize().padding(innerPadding)) {
            when (selectedTab) {
                AppTab.CATALOG -> CatalogScreen(
                    repository = repository,
                    onAddToCart = { product ->
                        val existing = cartItems.find { it.product.id == product.id }
                        cartItems = if (existing != null) {
                            cartItems.map {
                                if (it.product.id == product.id) it.copy(quantity = it.quantity + 1) else it
                            }
                        } else {
                            cartItems + CartItem(product = product, quantity = 1)
                        }
                    },
                )
                AppTab.CART -> CartCheckoutScreen(
                    repository = repository,
                    cartItems = cartItems,
                    onUpdateQuantity = { productId, newQty ->
                        cartItems = if (newQty <= 0) {
                            cartItems.filterNot { it.product.id == productId }
                        } else {
                            cartItems.map {
                                if (it.product.id == productId) it.copy(quantity = newQty) else it
                            }
                        }
                    },
                    onOrderPlaced = {
                        cartItems = emptyList()
                        selectedTab = AppTab.ORDERS
                    },
                )
                AppTab.ORDERS -> OrdersScreen(repository = repository)
                AppTab.INVOICES -> InvoicesScreen(repository = repository)
                AppTab.PROFILE -> ProfileScreen(
                    user = user,
                    onLogout = {
                        repository.logout()
                        cartItems = emptyList()
                        currentUser = null
                        authRoute = AuthRoute.LOGIN
                    },
                )
            }
        }
    }
}
