package com.pesenhub.jenggirat

import android.util.Base64
import java.security.SecureRandom
import java.util.StringTokenizer
import javax.crypto.Cipher
import javax.crypto.SecretKey
import javax.crypto.spec.IvParameterSpec
import javax.crypto.spec.SecretKeySpec

/**
 * Helper Enkripsi & Dekripsi AES/CBC/PKCS5PADDING (Modul 11 PML - Kriptografi AES).
 * Digunakan untuk mengamankan data sensitif transaksi (no HP pelanggan, catatan)
 * sebelum disimpan ke Firestore & SQLite.
 */
object AesCryptoHelper {

    private val VALID_KEY_LENGTHS = setOf(16, 24, 32)
    private const val DUMMY_PREFIX = "0000000000000000:;"
    private const val ENC_HEADER = "ENC::"

    private fun getSecretKey(secret: String = BuildConfig.AES_SECRET_KEY): SecretKey {
        val normalized = when {
            secret.length in VALID_KEY_LENGTHS -> secret
            secret.length > 32 -> secret.substring(0, 32)
            secret.length > 24 -> secret.padEnd(32, '0')
            secret.length > 16 -> secret.padEnd(24, '0')
            else -> secret.padEnd(16, '0')
        }
        return SecretKeySpec(normalized.toByteArray(Charsets.UTF_8), "AES")
    }

    private fun generateInitVect(): IvParameterSpec {
        val iv = ByteArray(16)
        SecureRandom().nextBytes(iv)
        return IvParameterSpec(iv)
    }

    fun encrypt(plainText: String, secret: String = BuildConfig.AES_SECRET_KEY): String {
        if (plainText.isBlank() || plainText == "-") return plainText
        return try {
            val secretKey = getSecretKey(secret)
            val ivSpec = generateInitVect()
            val cipher = Cipher.getInstance("AES/CBC/PKCS5PADDING")
            cipher.init(Cipher.ENCRYPT_MODE, secretKey, ivSpec)
            val encryptedBytes = cipher.doFinal((DUMMY_PREFIX + plainText).toByteArray(Charsets.UTF_8))
            val ivBase64 = Base64.encodeToString(ivSpec.iv, Base64.NO_WRAP)
            val cipherBase64 = Base64.encodeToString(encryptedBytes, Base64.NO_WRAP)
            "$ENC_HEADER$ivBase64:$cipherBase64"
        } catch (_: Exception) {
            plainText
        }
    }

    fun decryptIfEncrypted(value: String, secret: String = BuildConfig.AES_SECRET_KEY): String {
        if (!value.startsWith(ENC_HEADER)) return value
        return try {
            val payload = value.removePrefix(ENC_HEADER)
            val parts = payload.split(":", limit = 2)
            if (parts.size != 2) return value
            val ivBytes = Base64.decode(parts[0], Base64.NO_WRAP)
            val cipherBytes = Base64.decode(parts[1], Base64.NO_WRAP)
            val cipher = Cipher.getInstance("AES/CBC/PKCS5PADDING")
            cipher.init(Cipher.DECRYPT_MODE, getSecretKey(secret), IvParameterSpec(ivBytes))
            val decryptedStr = String(cipher.doFinal(cipherBytes), Charsets.UTF_8)
            val tokens = StringTokenizer(decryptedStr, ":;")
            if (tokens.countTokens() >= 2) {
                tokens.nextToken()
                tokens.nextToken()
            } else {
                decryptedStr.removePrefix(DUMMY_PREFIX)
            }
        } catch (_: Exception) {
            value
        }
    }
}
