package `in`.pharmacyfantasy.chemist.data.local

import android.content.Context
import androidx.security.crypto.EncryptedSharedPreferences
import androidx.security.crypto.MasterKey

interface TokenStore {
    fun saveTokens(accessToken: String, refreshToken: String?)
    fun getAccessToken(): String?
    fun getRefreshToken(): String?
    fun clear()
}

class EncryptedTokenStore(context: Context) : TokenStore {
    private val masterKey = MasterKey.Builder(context)
        .setKeyScheme(MasterKey.KeyScheme.AES256_GCM)
        .build()

    private val prefs = EncryptedSharedPreferences.create(
        context,
        "pharmacy_fantasy_secure_prefs",
        masterKey,
        EncryptedSharedPreferences.PrefKeyEncryptionScheme.AES256_SIV,
        EncryptedSharedPreferences.PrefValueEncryptionScheme.AES256_GCM,
    )

    override fun saveTokens(accessToken: String, refreshToken: String?) {
        prefs.edit()
            .putString(KEY_ACCESS, accessToken)
            .putString(KEY_REFRESH, refreshToken)
            .apply()
    }

    override fun getAccessToken(): String? = prefs.getString(KEY_ACCESS, null)

    override fun getRefreshToken(): String? = prefs.getString(KEY_REFRESH, null)

    override fun clear() {
        prefs.edit().clear().apply()
    }

    private companion object {
        const val KEY_ACCESS = "access_token"
        const val KEY_REFRESH = "refresh_token"
    }
}

class InMemoryTokenStore : TokenStore {
    private var access: String? = null
    private var refresh: String? = null

    override fun saveTokens(accessToken: String, refreshToken: String?) {
        access = accessToken
        refresh = refreshToken
    }

    override fun getAccessToken(): String? = access

    override fun getRefreshToken(): String? = refresh

    override fun clear() {
        access = null
        refresh = null
    }
}
