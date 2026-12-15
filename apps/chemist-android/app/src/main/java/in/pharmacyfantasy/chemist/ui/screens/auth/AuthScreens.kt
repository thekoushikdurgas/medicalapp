package `in`.pharmacyfantasy.chemist.ui.screens.auth

import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.Button
import androidx.compose.material3.CircularProgressIndicator
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedButton
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.rememberCoroutineScope
import androidx.compose.runtime.setValue
import androidx.compose.ui.Modifier
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.input.PasswordVisualTransformation
import androidx.compose.ui.text.input.VisualTransformation
import androidx.compose.ui.unit.dp
import `in`.pharmacyfantasy.chemist.data.repository.ChemistRepository
import `in`.pharmacyfantasy.chemist.domain.model.AuthSession
import kotlinx.coroutines.launch

@Composable
fun LoginScreen(
    repository: ChemistRepository,
    onLoginSuccess: (AuthSession) -> Unit,
    onNavigateRegister: () -> Unit,
) {
    val scope = rememberCoroutineScope()
    var identifier by remember { mutableStateOf("") }
    var password by remember { mutableStateOf("") }
    var showPassword by remember { mutableStateOf(false) }
    var loading by remember { mutableStateOf(false) }
    var error by remember { mutableStateOf<String?>(null) }

    Column(
        modifier = Modifier
            .fillMaxSize()
            .padding(24.dp),
        verticalArrangement = Arrangement.Center,
    ) {
        Text("PHARMACY FANTASY", color = MaterialTheme.colorScheme.primary, fontWeight = FontWeight.Bold)
        Text("Chemist Sign In", style = MaterialTheme.typography.headlineMedium, fontWeight = FontWeight.Bold)
        Spacer(Modifier.height(16.dp))

        error?.let {
            Text(it, color = MaterialTheme.colorScheme.error)
            Spacer(Modifier.height(8.dp))
        }

        OutlinedTextField(
            value = identifier,
            onValueChange = { identifier = it },
            label = { Text("Email or phone") },
            singleLine = true,
            modifier = Modifier.fillMaxWidth(),
        )
        Spacer(Modifier.height(12.dp))
        OutlinedTextField(
            value = password,
            onValueChange = { password = it },
            label = { Text("Password") },
            singleLine = true,
            visualTransformation = if (showPassword) VisualTransformation.None else PasswordVisualTransformation(),
            modifier = Modifier.fillMaxWidth(),
        )
        TextButton(onClick = { showPassword = !showPassword }) {
            Text(if (showPassword) "Hide password" else "Show password")
        }
        Spacer(Modifier.height(8.dp))
        Button(
            onClick = {
                scope.launch {
                    loading = true
                    error = null
                    repository.login(identifier, password)
                        .onSuccess { onLoginSuccess(it) }
                        .onFailure { error = it.message ?: "Sign in failed" }
                    loading = false
                }
            },
            enabled = !loading && identifier.isNotBlank() && password.isNotBlank(),
            modifier = Modifier.fillMaxWidth(),
        ) {
            if (loading) CircularProgressIndicator(modifier = Modifier.height(18.dp))
            else Text("Sign in")
        }
        Spacer(Modifier.height(8.dp))
        OutlinedButton(onClick = onNavigateRegister, modifier = Modifier.fillMaxWidth()) {
            Text("Register new pharmacy")
        }
    }
}

@Composable
fun RegisterScreen(
    repository: ChemistRepository,
    onRegistered: (String) -> Unit,
    onBackToLogin: () -> Unit,
) {
    val scope = rememberCoroutineScope()
    var fullName by remember { mutableStateOf("") }
    var phone by remember { mutableStateOf("") }
    var email by remember { mutableStateOf("") }
    var password by remember { mutableStateOf("") }
    var shopName by remember { mutableStateOf("") }
    var shopAddress by remember { mutableStateOf("") }
    var gstin by remember { mutableStateOf("") }
    var drugLicenseNo by remember { mutableStateOf("") }
    var area by remember { mutableStateOf("") }
    var loading by remember { mutableStateOf(false) }
    var error by remember { mutableStateOf<String?>(null) }

    Column(
        modifier = Modifier
            .fillMaxSize()
            .verticalScroll(rememberScrollState())
            .padding(24.dp),
    ) {
        Text("RETAIL PHARMACY ONBOARDING", color = MaterialTheme.colorScheme.primary, fontWeight = FontWeight.Bold)
        Text("Request Account", style = MaterialTheme.typography.headlineMedium, fontWeight = FontWeight.Bold)
        Spacer(Modifier.height(12.dp))

        error?.let {
            Text(it, color = MaterialTheme.colorScheme.error)
            Spacer(Modifier.height(8.dp))
        }

        OutlinedTextField(value = fullName, onValueChange = { fullName = it }, label = { Text("Owner full name") }, modifier = Modifier.fillMaxWidth())
        Spacer(Modifier.height(8.dp))
        OutlinedTextField(value = phone, onValueChange = { phone = it }, label = { Text("Phone number") }, modifier = Modifier.fillMaxWidth())
        Spacer(Modifier.height(8.dp))
        OutlinedTextField(value = email, onValueChange = { email = it }, label = { Text("Email (optional)") }, modifier = Modifier.fillMaxWidth())
        Spacer(Modifier.height(8.dp))
        OutlinedTextField(
            value = password,
            onValueChange = { password = it },
            label = { Text("Password (min 12 chars)") },
            visualTransformation = PasswordVisualTransformation(),
            modifier = Modifier.fillMaxWidth(),
        )
        Spacer(Modifier.height(8.dp))
        OutlinedTextField(value = shopName, onValueChange = { shopName = it }, label = { Text("Shop name") }, modifier = Modifier.fillMaxWidth())
        Spacer(Modifier.height(8.dp))
        OutlinedTextField(value = shopAddress, onValueChange = { shopAddress = it }, label = { Text("Shop address") }, modifier = Modifier.fillMaxWidth())
        Spacer(Modifier.height(8.dp))
        OutlinedTextField(value = gstin, onValueChange = { gstin = it }, label = { Text("GSTIN (optional)") }, modifier = Modifier.fillMaxWidth())
        Spacer(Modifier.height(8.dp))
        OutlinedTextField(value = drugLicenseNo, onValueChange = { drugLicenseNo = it }, label = { Text("Drug Licence No (optional)") }, modifier = Modifier.fillMaxWidth())
        Spacer(Modifier.height(8.dp))
        OutlinedTextField(value = area, onValueChange = { area = it }, label = { Text("Area / Beat (optional)") }, modifier = Modifier.fillMaxWidth())
        Spacer(Modifier.height(16.dp))

        Button(
            onClick = {
                scope.launch {
                    loading = true
                    error = null
                    repository.registerShopkeeper(
                        fullName = fullName,
                        phone = phone,
                        password = password,
                        shopName = shopName,
                        shopAddress = shopAddress,
                        email = email.ifBlank { null },
                        gstin = gstin.ifBlank { null },
                        drugLicenseNo = drugLicenseNo.ifBlank { null },
                        area = area.ifBlank { null },
                    ).onSuccess { onRegistered(it) }
                        .onFailure { error = it.message ?: "Registration failed" }
                    loading = false
                }
            },
            enabled = !loading && fullName.isNotBlank() && phone.isNotBlank() && password.length >= 12 && shopName.isNotBlank() && shopAddress.isNotBlank(),
            modifier = Modifier.fillMaxWidth(),
        ) {
            Text(if (loading) "Submitting..." else "Submit registration")
        }
        TextButton(onClick = onBackToLogin, modifier = Modifier.fillMaxWidth()) {
            Text("Back to sign in")
        }
    }
}

@Composable
fun PendingApprovalScreen(
    message: String,
    onBackToLogin: () -> Unit,
) {
    Column(
        modifier = Modifier
            .fillMaxSize()
            .padding(24.dp),
        verticalArrangement = Arrangement.Center,
    ) {
        Text("PENDING VERIFICATION", color = MaterialTheme.colorScheme.primary, fontWeight = FontWeight.Bold)
        Spacer(Modifier.height(8.dp))
        Text(message, style = MaterialTheme.typography.bodyLarge)
        Spacer(Modifier.height(16.dp))
        Button(onClick = onBackToLogin, modifier = Modifier.fillMaxWidth()) {
            Text("Back to sign in")
        }
    }
}
