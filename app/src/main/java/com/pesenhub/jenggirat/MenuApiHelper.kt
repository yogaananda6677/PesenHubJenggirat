package com.pesenhub.jenggirat

import android.content.Context
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.withContext
import org.json.JSONArray
import org.json.JSONObject
import java.io.BufferedReader
import java.io.InputStreamReader
import java.io.OutputStreamWriter
import java.net.HttpURLConnection
import java.net.URL

/**
 * Helper API Master Data Menu (Laravel + MySQL) menggunakan Kotlin Coroutines (Modul 12 PML).
 * Seluruh operasi jaringan (select, insert, update, delete) berjalan di Dispatchers.IO.
 */
object MenuApiHelper {

    private const val PREF_NAME = "SyncPref"
    private const val KEY_SERVER_URL = "server_url"
    const val DEFAULT_SERVER_URL = "https://pml-web-jenggirat.buildwithyoga.my.id"

    fun getBaseUrl(context: Context): String {
        val pref = context.getSharedPreferences(PREF_NAME, Context.MODE_PRIVATE)
        return pref.getString(KEY_SERVER_URL, DEFAULT_SERVER_URL)
            ?.trimEnd('/')
            ?.ifEmpty { DEFAULT_SERVER_URL }
            ?: DEFAULT_SERVER_URL
    }

    suspend fun fetchMenus(context: Context, onlyAvailable: Boolean = false): List<MenuKelolaModel> =
        withContext(Dispatchers.IO) {
            val suffix = if (onlyAvailable) "?only_available=1" else ""
            val url = URL("${getBaseUrl(context)}/api/menus$suffix")
            val conn = (url.openConnection() as HttpURLConnection).apply {
                requestMethod = "GET"
                connectTimeout = 10000
                readTimeout = 10000
                setRequestProperty("Accept", "application/json")
            }

            try {
                val code = conn.responseCode
                val stream = if (code in 200..299) conn.inputStream else conn.errorStream
                val body = BufferedReader(InputStreamReader(stream)).use { it.readText() }
                if (code !in 200..299) {
                    throw RuntimeException("HTTP $code: $body")
                }

                val root = JSONObject(body)
                val arr = root.optJSONArray("data") ?: JSONArray()
                val result = ArrayList<MenuKelolaModel>(arr.length())
                for (i in 0 until arr.length()) {
                    val obj = arr.getJSONObject(i)
                    result.add(parseMenu(obj))
                }
                result
            } finally {
                conn.disconnect()
            }
        }

    suspend fun saveMenu(context: Context, menu: MenuKelolaModel, isEdit: Boolean): MenuKelolaModel =
        withContext(Dispatchers.IO) {
            val endpoint = if (isEdit) {
                "${getBaseUrl(context)}/api/menus/${menu.sku}"
            } else {
                "${getBaseUrl(context)}/api/menus"
            }
            val method = if (isEdit) "PUT" else "POST"

            val payload = JSONObject().apply {
                put("sku", menu.sku)
                put("name", menu.name)
                put("category", menu.category)
                put("description", menu.description)
                put("image_url", menu.imageUrl)
                put("hpp_amount", menu.hppAmount)
                put("base_price", menu.price)
                put("is_available", menu.available)
                val chObj = JSONObject()
                menu.channelPrices.forEach { (k, v) -> chObj.put(k, v) }
                put("channel_prices", chObj)
            }

            val conn = (URL(endpoint).openConnection() as HttpURLConnection).apply {
                requestMethod = method
                connectTimeout = 10000
                readTimeout = 10000
                doOutput = true
                setRequestProperty("Content-Type", "application/json")
                setRequestProperty("Accept", "application/json")
            }

            try {
                OutputStreamWriter(conn.outputStream).use { it.write(payload.toString()) }
                val code = conn.responseCode
                val stream = if (code in 200..299) conn.inputStream else conn.errorStream
                val body = BufferedReader(InputStreamReader(stream)).use { it.readText() }
                if (code !in 200..299) {
                    throw RuntimeException("HTTP $code: $body")
                }
                val root = JSONObject(body)
                parseMenu(root.getJSONObject("data"))
            } finally {
                conn.disconnect()
            }
        }

    suspend fun toggleAvailability(context: Context, sku: String, isAvailable: Boolean): Boolean =
        withContext(Dispatchers.IO) {
            val url = URL("${getBaseUrl(context)}/api/menus/$sku/availability")
            val payload = JSONObject().apply { put("is_available", isAvailable) }
            val conn = (url.openConnection() as HttpURLConnection).apply {
                requestMethod = "PATCH"
                connectTimeout = 10000
                readTimeout = 10000
                doOutput = true
                setRequestProperty("Content-Type", "application/json")
                setRequestProperty("Accept", "application/json")
            }

            try {
                OutputStreamWriter(conn.outputStream).use { it.write(payload.toString()) }
                val code = conn.responseCode
                code in 200..299
            } finally {
                conn.disconnect()
            }
        }

    suspend fun deleteMenu(context: Context, sku: String): Boolean =
        withContext(Dispatchers.IO) {
            val url = URL("${getBaseUrl(context)}/api/menus/$sku")
            val conn = (url.openConnection() as HttpURLConnection).apply {
                requestMethod = "DELETE"
                connectTimeout = 10000
                readTimeout = 10000
                setRequestProperty("Accept", "application/json")
            }

            try {
                val code = conn.responseCode
                code in 200..299
            } finally {
                conn.disconnect()
            }
        }

    private fun parseMenu(obj: JSONObject): MenuKelolaModel {
        val chMap = HashMap<String, Long>()
        val chObj = obj.optJSONObject("channel_prices")
        if (chObj != null) {
            val keys = chObj.keys()
            while (keys.hasNext()) {
                val key = keys.next()
                chMap[key.uppercase()] = chObj.optLong(key, 0L)
            }
        }
        val basePrice = obj.optLong("base_price", 0L)
        val offlinePrice = chMap["OFFLINE"] ?: basePrice

        return MenuKelolaModel(
            id = obj.optString("sku", obj.optString("id", "")),
            sku = obj.optString("sku", ""),
            name = obj.optString("name", ""),
            category = obj.optString("category", "Martabak Telur"),
            description = obj.optString("description", ""),
            price = offlinePrice,
            hppAmount = obj.optLong("hpp_amount", 0L),
            available = obj.optBoolean("is_available", true),
            imageUrl = obj.optString("image_url", "default_food_icon"),
            channelPrices = chMap
        )
    }
}
