package in.pharmacyfantasy.chemist

import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.compose.foundation.background
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.Button
import androidx.compose.material3.ButtonDefaults
import androidx.compose.material3.Card
import androidx.compose.material3.CardDefaults
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Surface
import androidx.compose.material3.Text
import androidx.compose.material3.lightColorScheme
import androidx.compose.runtime.Composable
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp

private val BrandGreen = Color(0xFF087F5B)
private val Canvas = Color(0xFFF5F7F6)

class MainActivity : ComponentActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContent {
            MaterialTheme(colorScheme = lightColorScheme(primary = BrandGreen, background = Canvas)) {
                ChemistHome()
            }
        }
    }
}

@Composable
private fun ChemistHome() {
    Surface(modifier = Modifier.fillMaxSize(), color = Canvas) {
        Column(modifier = Modifier.padding(horizontal = 22.dp, vertical = 28.dp)) {
            Row(modifier = Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.SpaceBetween) {
                Column {
                    Text("PHARMACY FANTASY", color = BrandGreen, fontSize = 11.sp, fontWeight = FontWeight.Bold, letterSpacing = 1.5.sp)
                    Text("Chemist workspace", fontSize = 25.sp, fontWeight = FontWeight.Bold, color = Color(0xFF14231F))
                }
                Text("V1", color = BrandGreen, fontWeight = FontWeight.Bold)
            }
            Spacer(Modifier.height(28.dp))
            Card(shape = RoundedCornerShape(22.dp), colors = CardDefaults.cardColors(containerColor = Color.White)) {
                Column(Modifier.padding(22.dp)) {
                    Text("Your wholesale medicine desk", fontSize = 21.sp, fontWeight = FontWeight.Bold, color = Color(0xFF14231F))
                    Spacer(Modifier.height(8.dp))
                    Text("Browse the verified catalogue, compare trade offers and place orders with your approved account.", color = Color(0xFF687771), lineHeight = 22.sp)
                    Spacer(Modifier.height(18.dp))
                    Button(onClick = { /* Connect sign-in and catalogue navigation in Identity phase. */ }, colors = ButtonDefaults.buttonColors(containerColor = BrandGreen), modifier = Modifier.fillMaxWidth()) {
                        Text("Sign in to continue")
                    }
                }
            }
            Spacer(Modifier.height(20.dp))
            Text("WHAT YOU CAN DO", color = BrandGreen, fontSize = 11.sp, fontWeight = FontWeight.Bold, letterSpacing = 1.4.sp)
            Spacer(Modifier.height(10.dp))
            FeatureRow("01", "Medicine catalogue", "Search by brand, composition and manufacturer")
            FeatureRow("02", "Wholesale ordering", "Review rates, discounts and order quantities")
            FeatureRow("03", "Order tracking", "Follow confirmation, packing and delivery")
            FeatureRow("04", "Invoices & ledger", "Access bills, receipts and account balance")
            Spacer(Modifier.weight(1f))
            Text("Orders are available around the clock. Fulfilment follows warehouse operating and delivery schedules.", color = Color(0xFF687771), fontSize = 12.sp, lineHeight = 18.sp)
        }
    }
}

@Composable
private fun FeatureRow(number: String, title: String, detail: String) {
    Card(modifier = Modifier.fillMaxWidth().padding(vertical = 5.dp), shape = RoundedCornerShape(15.dp), colors = CardDefaults.cardColors(containerColor = Color.White)) {
        Row(modifier = Modifier.padding(15.dp)) {
            Text(number, color = BrandGreen, fontWeight = FontWeight.Bold)
            Column(modifier = Modifier.padding(start = 14.dp)) {
                Text(title, fontWeight = FontWeight.SemiBold, color = Color(0xFF14231F))
                Text(detail, color = Color(0xFF687771), fontSize = 12.sp)
            }
        }
    }
}
