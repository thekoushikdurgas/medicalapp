package `in`.pharmacyfantasy.chemist.ui.screens.orders

import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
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
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableIntStateOf
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Modifier
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import `in`.pharmacyfantasy.chemist.data.repository.ChemistRepository
import `in`.pharmacyfantasy.chemist.domain.model.Invoice
import `in`.pharmacyfantasy.chemist.domain.model.Order
import `in`.pharmacyfantasy.chemist.domain.model.User

@Composable
fun OrdersScreen(repository: ChemistRepository) {
    var reloadKey by remember { mutableIntStateOf(0) }
    var loading by remember { mutableStateOf(true) }
    var error by remember { mutableStateOf<String?>(null) }
    var orders by remember { mutableStateOf<List<Order>>(emptyList()) }

    LaunchedEffect(reloadKey) {
        loading = true
        error = null
        repository.orders()
            .onSuccess { orders = it }
            .onFailure { error = it.message ?: "Failed to load orders" }
        loading = false
    }

    Column(modifier = Modifier.fillMaxSize().padding(16.dp)) {
        Text("My Orders", style = MaterialTheme.typography.titleLarge, fontWeight = FontWeight.Bold)
        Spacer(Modifier.height(12.dp))
        when {
            loading -> CircularProgressIndicator()
            error != null -> {
                Text(error ?: "Error", color = MaterialTheme.colorScheme.error)
                OutlinedButton(onClick = { reloadKey++ }) { Text("Retry") }
            }
            orders.isEmpty() -> Text("No orders placed yet.")
            else -> LazyColumn(verticalArrangement = Arrangement.spacedBy(8.dp)) {
                items(orders, key = { it.id }) { order ->
                    Card(modifier = Modifier.fillMaxWidth()) {
                        Column(modifier = Modifier.padding(14.dp)) {
                            Text("${order.orderNumber} • ${order.status}", fontWeight = FontWeight.Bold)
                            Text("Net Total: ₹${order.netAmount}")
                            Text("Placed: ${order.placedAt}", style = MaterialTheme.typography.bodySmall)
                        }
                    }
                }
            }
        }
    }
}

@Composable
fun InvoicesScreen(repository: ChemistRepository) {
    var reloadKey by remember { mutableIntStateOf(0) }
    var loading by remember { mutableStateOf(true) }
    var error by remember { mutableStateOf<String?>(null) }
    var invoices by remember { mutableStateOf<List<Invoice>>(emptyList()) }

    LaunchedEffect(reloadKey) {
        loading = true
        error = null
        repository.invoices()
            .onSuccess { invoices = it }
            .onFailure { error = it.message ?: "Failed to load invoices" }
        loading = false
    }

    Column(modifier = Modifier.fillMaxSize().padding(16.dp)) {
        Text("Invoices", style = MaterialTheme.typography.titleLarge, fontWeight = FontWeight.Bold)
        Spacer(Modifier.height(12.dp))
        when {
            loading -> CircularProgressIndicator()
            error != null -> {
                Text(error ?: "Error", color = MaterialTheme.colorScheme.error)
                OutlinedButton(onClick = { reloadKey++ }) { Text("Retry") }
            }
            invoices.isEmpty() -> Text("No posted invoices yet.")
            else -> LazyColumn(verticalArrangement = Arrangement.spacedBy(8.dp)) {
                items(invoices, key = { it.id }) { inv ->
                    Card(modifier = Modifier.fillMaxWidth()) {
                        Column(modifier = Modifier.padding(14.dp)) {
                            Text(inv.invoiceNumber, fontWeight = FontWeight.Bold)
                            Text("Date: ${inv.invoiceDate} • Grand Total: ₹${inv.grandTotal}")
                            Text(if (inv.isPosted) "Posted" else "Draft", style = MaterialTheme.typography.bodySmall)
                        }
                    }
                }
            }
        }
    }
}

@Composable
fun ProfileScreen(
    user: User,
    onLogout: () -> Unit,
) {
    Column(modifier = Modifier.fillMaxSize().padding(16.dp)) {
        Text("Account Profile", style = MaterialTheme.typography.titleLarge, fontWeight = FontWeight.Bold)
        Spacer(Modifier.height(12.dp))
        Card(modifier = Modifier.fillMaxWidth()) {
            Column(modifier = Modifier.padding(16.dp)) {
                Text(user.fullName, fontWeight = FontWeight.Bold)
                Text("Role: ${user.role}")
                user.phone?.let { Text("Phone: $it") }
                user.email?.let { Text("Email: $it") }
                Text("Status: ${if (user.isActive) "Active" else "Inactive"}")
            }
        }
        Spacer(Modifier.height(16.dp))
        Button(onClick = onLogout, modifier = Modifier.fillMaxWidth()) {
            Text("Sign out")
        }
    }
}
