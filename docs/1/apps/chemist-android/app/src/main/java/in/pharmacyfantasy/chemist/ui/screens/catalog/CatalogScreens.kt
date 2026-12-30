package `in`.pharmacyfantasy.chemist.ui.screens.catalog

import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.material3.Button
import androidx.compose.material3.Card
import androidx.compose.material3.CircularProgressIndicator
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedButton
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableIntStateOf
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.rememberCoroutineScope
import androidx.compose.runtime.setValue
import androidx.compose.ui.Modifier
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import `in`.pharmacyfantasy.chemist.data.repository.ChemistRepository
import `in`.pharmacyfantasy.chemist.domain.model.CartItem
import `in`.pharmacyfantasy.chemist.domain.model.Order
import `in`.pharmacyfantasy.chemist.domain.model.Product
import kotlinx.coroutines.launch

@Composable
fun CatalogScreen(
    repository: ChemistRepository,
    onAddToCart: (Product) -> Unit,
) {
    val scope = rememberCoroutineScope()
    var search by remember { mutableStateOf("") }
    var reloadKey by remember { mutableIntStateOf(0) }
    var loading by remember { mutableStateOf(true) }
    var error by remember { mutableStateOf<String?>(null) }
    var products by remember { mutableStateOf<List<Product>>(emptyList()) }

    LaunchedEffect(reloadKey) {
        loading = true
        error = null
        repository.products(search = search.ifBlank { null })
            .onSuccess { products = it }
            .onFailure { error = it.message ?: "Failed to load catalogue" }
        loading = false
    }

    Column(modifier = Modifier.fillMaxSize().padding(16.dp)) {
        Row(modifier = Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.spacedBy(8.dp)) {
            OutlinedTextField(
                value = search,
                onValueChange = { search = it },
                label = { Text("Search medicines") },
                singleLine = true,
                modifier = Modifier.weight(1f),
            )
            Button(onClick = { reloadKey++ }) { Text("Search") }
        }
        Spacer(Modifier.height(12.dp))

        when {
            loading -> CircularProgressIndicator()
            error != null -> {
                Text(error ?: "Error", color = MaterialTheme.colorScheme.error)
                Spacer(Modifier.height(8.dp))
                OutlinedButton(onClick = { reloadKey++ }) { Text("Retry") }
            }
            products.isEmpty() -> Text("No medicines matched your search.")
            else -> LazyColumn(verticalArrangement = Arrangement.spacedBy(8.dp)) {
                items(products, key = { it.id }) { product ->
                    Card(modifier = Modifier.fillMaxWidth()) {
                        Column(modifier = Modifier.padding(14.dp)) {
                            Text(product.name, fontWeight = FontWeight.Bold)
                            product.composition?.let { Text(it, style = MaterialTheme.typography.bodySmall) }
                            Text("Pack: ${product.packSize} • MRP: ${product.mrp ?: "—"} • ${product.availability}")
                            Spacer(Modifier.height(8.dp))
                            Button(
                                onClick = { scope.launch { onAddToCart(product) } },
                                enabled = product.availability != "OUT_OF_STOCK",
                            ) {
                                Text(if (product.availability == "OUT_OF_STOCK") "Out of stock" else "Add to cart")
                            }
                        }
                    }
                }
            }
        }
    }
}

@Composable
fun CartCheckoutScreen(
    repository: ChemistRepository,
    cartItems: List<CartItem>,
    onUpdateQuantity: (String, Int) -> Unit,
    onOrderPlaced: (Order) -> Unit,
) {
    val scope = rememberCoroutineScope()
    var remarks by remember { mutableStateOf("") }
    var loading by remember { mutableStateOf(false) }
    var error by remember { mutableStateOf<String?>(null) }

    Column(modifier = Modifier.fillMaxSize().padding(16.dp)) {
        Text("Wholesale Cart", style = MaterialTheme.typography.titleLarge, fontWeight = FontWeight.Bold)
        Spacer(Modifier.height(12.dp))

        error?.let {
            Text(it, color = MaterialTheme.colorScheme.error)
            Spacer(Modifier.height(8.dp))
        }

        if (cartItems.isEmpty()) {
            Text("Your cart is empty. Add medicines from the Catalogue tab.")
            return
        }

        LazyColumn(modifier = Modifier.weight(1f), verticalArrangement = Arrangement.spacedBy(8.dp)) {
            items(cartItems, key = { it.product.id }) { item ->
                Card(modifier = Modifier.fillMaxWidth()) {
                    Row(
                        modifier = Modifier.fillMaxWidth().padding(12.dp),
                        horizontalArrangement = Arrangement.SpaceBetween,
                    ) {
                        Column(modifier = Modifier.weight(1f)) {
                            Text(item.product.name, fontWeight = FontWeight.SemiBold)
                            Text("Pack: ${item.product.packSize}")
                        }
                        Row(horizontalArrangement = Arrangement.spacedBy(6.dp)) {
                            OutlinedButton(onClick = { onUpdateQuantity(item.product.id, item.quantity - 1) }) { Text("-") }
                            Text("${item.quantity}", modifier = Modifier.padding(top = 10.dp))
                            OutlinedButton(onClick = { onUpdateQuantity(item.product.id, item.quantity + 1) }) { Text("+") }
                        }
                    }
                }
            }
        }

        OutlinedTextField(
            value = remarks,
            onValueChange = { remarks = it },
            label = { Text("Delivery remarks (optional)") },
            modifier = Modifier.fillMaxWidth(),
        )
        Spacer(Modifier.height(10.dp))
        Button(
            onClick = {
                scope.launch {
                    loading = true
                    error = null
                    repository.placeOrder(cartItems, remarks.ifBlank { null })
                        .onSuccess { onOrderPlaced(it) }
                        .onFailure { error = it.message ?: "Order placement failed" }
                    loading = false
                }
            },
            enabled = !loading,
            modifier = Modifier.fillMaxWidth(),
        ) {
            Text(if (loading) "Placing order..." else "Place wholesale order")
        }
    }
}
