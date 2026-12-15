package `in`.pharmacyfantasy.chemist.data.remote

import `in`.pharmacyfantasy.chemist.data.local.TokenStore
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.withContext
import okhttp3.MediaType.Companion.toMediaType
import okhttp3.OkHttpClient
import okhttp3.Request
import okhttp3.RequestBody.Companion.toRequestBody
import org.json.JSONArray
import org.json.JSONObject
import java.io.IOException

class GraphQLException(
    message: String,
    val statusCode: Int? = null,
    val code: String? = null,
) : Exception(message)

class GraphQLClient(
    private val endpoint: String,
    private val tokenStore: TokenStore,
    private val httpClient: OkHttpClient = OkHttpClient(),
) {
    private val jsonMediaType = "application/json; charset=utf-8".toMediaType()

    suspend fun execute(
        query: String,
        variables: JSONObject? = null,
    ): JSONObject = withContext(Dispatchers.IO) {
        val payload = JSONObject().apply {
            put("query", query)
            if (variables != null) {
                put("variables", variables)
            }
        }

        val requestBuilder = Request.Builder()
            .url(endpoint)
            .post(payload.toString().toRequestBody(jsonMediaType))
            .header("Content-Type", "application/json")

        tokenStore.getAccessToken()?.takeIf { it.isNotBlank() }?.let { token ->
            requestBuilder.header("Authorization", "Bearer $token")
        }

        val response = try {
            httpClient.newCall(requestBuilder.build()).execute()
        } catch (e: IOException) {
            throw GraphQLException("Network error: ${e.message ?: "Unable to reach server"}")
        }

        response.use { res ->
            val rawBody = res.body?.string().orEmpty()
            if (!res.isSuccessful) {
                val code = if (res.code == 401) "UNAUTHORIZED" else "HTTP_${res.code}"
                throw GraphQLException("HTTP ${res.code}: ${res.message}", statusCode = res.code, code = code)
            }

            val json = try {
                JSONObject(rawBody)
            } catch (e: Exception) {
                throw GraphQLException("Invalid server response")
            }

            val errors: JSONArray? = json.optJSONArray("errors")
            if (errors != null && errors.length() > 0) {
                val first = errors.optJSONObject(0)
                val msg = first?.optString("message").orEmpty().ifBlank { "GraphQL request failed" }
                throw GraphQLException(msg)
            }

            json.optJSONObject("data") ?: JSONObject()
        }
    }
}
