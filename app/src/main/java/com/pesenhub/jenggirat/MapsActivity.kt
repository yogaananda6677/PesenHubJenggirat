package com.pesenhub.jenggirat

import android.Manifest
import android.content.pm.PackageManager
import android.graphics.Color
import android.graphics.Paint
import android.location.Geocoder
import android.location.Location
import android.os.Bundle
import android.preference.PreferenceManager
import android.view.View
import android.widget.Toast
import androidx.appcompat.app.AppCompatActivity
import androidx.core.app.ActivityCompat
import androidx.lifecycle.lifecycleScope
import com.google.android.gms.location.FusedLocationProviderClient
import com.google.android.gms.location.LocationServices
import com.google.android.gms.location.Priority
import com.pesenhub.jenggirat.databinding.ActivityMapsBinding
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.launch
import kotlinx.coroutines.withContext
import org.osmdroid.bonuspack.routing.OSRMRoadManager
import org.osmdroid.bonuspack.routing.Road
import org.osmdroid.bonuspack.routing.RoadManager
import org.osmdroid.config.Configuration
import org.osmdroid.tileprovider.tilesource.TileSourceFactory
import org.osmdroid.util.GeoPoint
import org.osmdroid.views.overlay.Marker
import org.osmdroid.views.overlay.Overlay
import org.osmdroid.views.overlay.Polygon
import org.osmdroid.views.overlay.Polyline
import org.osmdroid.views.overlay.compass.CompassOverlay
import org.osmdroid.views.overlay.compass.InternalCompassOrientationProvider
import org.osmdroid.views.overlay.mylocation.GpsMyLocationProvider
import org.osmdroid.views.overlay.mylocation.MyLocationNewOverlay
import org.json.JSONObject
import java.io.BufferedReader
import java.io.InputStreamReader
import java.net.HttpURLConnection
import java.net.URL

/**
 * OpenStreetMaps Lanjut (Modul 09 PML):
 * CompassOverlay, MyLocationNewOverlay, Marker, Polyline, Polygon Zona Antar,
 * Geocoder search, dan OSRMRoadManager routing di Dispatchers.IO.
 */
class MapsActivity : AppCompatActivity(), View.OnClickListener {

    lateinit var b: ActivityMapsBinding
    private lateinit var fusedLocationClient: FusedLocationProviderClient

    // Koordinat Outlet Martabak Jenggirat (Katang, Ngasem, Kediri)
    private val outletPoint = GeoPoint(-7.811504, 112.050470)
    private var currentLat: Double = -7.811504
    private var currentLng: Double = 112.050470
    private var markerUser: Marker? = null
    private val arrayOverlay = ArrayList<Overlay>()

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)

        Configuration.getInstance().load(
            applicationContext,
            PreferenceManager.getDefaultSharedPreferences(applicationContext)
        )

        b = ActivityMapsBinding.inflate(layoutInflater)
        setContentView(b.root)

        fusedLocationClient = LocationServices.getFusedLocationProviderClient(this)

        b.mapView.setTileSource(TileSourceFactory.MAPNIK)
        b.mapView.setMultiTouchControls(true)
        b.mapView.controller.setZoom(16.0)
        b.mapView.controller.setCenter(outletPoint)

        // CompassOverlay (Modul 09)
        val compass = CompassOverlay(
            applicationContext,
            InternalCompassOrientationProvider(applicationContext),
            b.mapView
        )
        compass.enableCompass()
        b.mapView.overlays.add(compass)

        // MyLocationNewOverlay (Modul 09)
        val myLocationOverlay = MyLocationNewOverlay(
            GpsMyLocationProvider(applicationContext),
            b.mapView
        )
        myLocationOverlay.enableMyLocation()
        b.mapView.overlays.add(myLocationOverlay)

        // Marker Lokasi Outlet
        val markerOutlet = Marker(b.mapView)
        markerOutlet.position = outletPoint
        markerOutlet.setAnchor(Marker.ANCHOR_CENTER, Marker.ANCHOR_BOTTOM)
        markerOutlet.title = "Martabak & Terang Bulan Jenggirat"
        markerOutlet.snippet = "Jl. Erlangga (Katang), Ngasem, Kediri"
        b.mapView.overlays.add(markerOutlet)
        b.mapView.invalidate()

        b.txInfoLokasi.text = "Outlet: Martabak Jenggirat (-7.8115, 112.0505) - Jl. Erlangga, Katang"

        listOf(
            b.btnPusatOutlet,
            b.btnLokasiSaya,
            b.btnCari,
            b.btnRuteOutlet,
            b.btnZonaAntar,
            b.btnClearOverlay
        ).forEach { it.setOnClickListener(this) }

        cekIzinLokasiDanMuat()
    }

    override fun onClick(v: View?) {
        when (v?.id) {
            R.id.btnPusatOutlet -> {
                b.mapView.controller.animateTo(outletPoint)
                b.mapView.controller.setZoom(16.5)
                Toast.makeText(this, "Berpindah ke Outlet Jenggirat", Toast.LENGTH_SHORT).show()
            }
            R.id.btnLokasiSaya -> ambilLokasiGps()
            R.id.btnCari -> {
                val tujuan = b.edTujuan.text.toString().trim()
                if (tujuan.isEmpty()) {
                    b.edTujuan.error = "Masukkan nama lokasi tujuan"
                } else {
                    cariLokasi(tujuan)
                }
            }
            R.id.btnRuteOutlet -> {
                drawRoute(
                    startPoint = GeoPoint(currentLat, currentLng),
                    endPoint = outletPoint,
                    tujuanLabel = "Outlet Jenggirat"
                )
            }
            R.id.btnZonaAntar -> drawPolygonZonaAntar()
            R.id.btnClearOverlay -> {
                for (i in arrayOverlay.size - 1 downTo 0) {
                    b.mapView.overlays.remove(arrayOverlay[i])
                }
                arrayOverlay.clear()
                b.mapView.invalidate()
                b.txJarakInfo.text = "Overlay peta dibersihkan"
            }
        }
    }

    private fun drawPolygonZonaAntar() {
        val polygon = Polygon()
        val lat = outletPoint.latitude
        val lng = outletPoint.longitude
        val points = listOf(
            GeoPoint(lat + 0.015, lng + 0.015),
            GeoPoint(lat + 0.015, lng - 0.015),
            GeoPoint(lat - 0.015, lng - 0.015),
            GeoPoint(lat - 0.015, lng + 0.015)
        )
        polygon.points = points
        polygon.fillColor = Color.argb(65, 249, 115, 22)
        polygon.strokeColor = Color.rgb(234, 88, 12)
        polygon.strokeWidth = 5f
        polygon.title = "Zona Pengantaran Gratis Outlet Jenggirat (±1.5 km)"
        b.mapView.overlays.add(polygon)
        arrayOverlay.add(polygon)
        b.mapView.invalidate()

        val bbox = polygon.bounds
        if (bbox != null) {
            b.mapView.zoomToBoundingBox(bbox, true, 120)
        }
        b.txJarakInfo.text = "Zona Antar Outlet Jenggirat ditampilkan (±1.5 km)"
    }

    private fun cariLokasi(query: String) {
        lifecycleScope.launch(Dispatchers.IO) {
            try {
                val geocoder = Geocoder(this@MapsActivity)
                @Suppress("DEPRECATION")
                val arrAlamat = geocoder.getFromLocationName(query, 5)
                if (!arrAlamat.isNullOrEmpty()) {
                    val alamat = arrAlamat[0]
                    val target = GeoPoint(alamat.latitude, alamat.longitude)
                    withContext(Dispatchers.Main) {
                        drawRoute(outletPoint, target, query)
                    }
                } else {
                    withContext(Dispatchers.Main) {
                        Toast.makeText(this@MapsActivity, "Lokasi '$query' tidak ditemukan", Toast.LENGTH_SHORT).show()
                    }
                }
            } catch (e: Exception) {
                withContext(Dispatchers.Main) {
                    Toast.makeText(this@MapsActivity, "Geocoder error: ${e.message}", Toast.LENGTH_SHORT).show()
                }
            }
        }
    }

    private fun drawRoute(startPoint: GeoPoint, endPoint: GeoPoint, tujuanLabel: String) {
        b.txJarakInfo.text = "Menghitung rute menuju $tujuanLabel..."
        lifecycleScope.launch(Dispatchers.IO) {
            val roadManager = OSRMRoadManager(
                applicationContext,
                "pesenhub/jenggirat/1.0"
            ).apply {
                setService("https://router.project-osrm.org/route/v1/driving/")
                setMean("")
            }
            val waypoints = arrayListOf(startPoint, endPoint)
            val road: Road? = try {
                roadManager.getRoad(waypoints)
            } catch (_: Exception) {
                null
            }

            // Fallback GeoJSON OSRM jika osmbonuspack melempar JSONException (mis. bundaran tanpa field "exit")
            val fallbackRoute = if (road == null || road.mStatus != Road.STATUS_OK) {
                fetchOsrmGeoJsonFallback(startPoint, endPoint)
            } else {
                null
            }

            withContext(Dispatchers.Main) {
                if (road != null && road.mStatus == Road.STATUS_OK) {
                    val jarak = String.format("%.2f km", road.mLength)
                    var detik = road.mDuration.toLong()
                    val jam = detik / 3600
                    val menit = (detik % 3600) / 60
                    detik %= 60

                    b.txJarakInfo.text = "Rute ke $tujuanLabel: $jarak, durasi ${jam}j ${menit}m ${detik}d"

                    val rutePolyline: Polyline = RoadManager.buildRoadOverlay(road)
                    rutePolyline.outlinePaint.color = Color.rgb(37, 99, 235)
                    rutePolyline.outlinePaint.strokeWidth = 10f
                    rutePolyline.outlinePaint.strokeJoin = Paint.Join.ROUND
                    tampilkanPolylineDanTujuan(rutePolyline, endPoint, tujuanLabel)
                } else if (fallbackRoute != null) {
                    val (points, distanceKm, durationSec) = fallbackRoute
                    val jarak = String.format("%.2f km", distanceKm)
                    val jam = durationSec / 3600
                    val menit = (durationSec % 3600) / 60
                    val detik = durationSec % 60

                    b.txJarakInfo.text = "Rute ke $tujuanLabel: $jarak, durasi ${jam}j ${menit}m ${detik}d"

                    val rutePolyline = Polyline().apply {
                        setPoints(points)
                        outlinePaint.color = Color.rgb(37, 99, 235)
                        outlinePaint.strokeWidth = 10f
                        outlinePaint.strokeJoin = Paint.Join.ROUND
                    }
                    tampilkanPolylineDanTujuan(rutePolyline, endPoint, tujuanLabel)
                } else {
                    Toast.makeText(
                        this@MapsActivity,
                        "Gagal mendapatkan rute perjalanan.",
                        Toast.LENGTH_SHORT
                    ).show()
                    b.txJarakInfo.text = "Gagal memuat rute OSRM (periksa koneksi internet)"
                }
            }
        }
    }

    private fun tampilkanPolylineDanTujuan(rutePolyline: Polyline, endPoint: GeoPoint, tujuanLabel: String) {
        b.mapView.overlays.add(rutePolyline)
        arrayOverlay.add(rutePolyline)

        val markerTujuan = Marker(b.mapView)
        markerTujuan.position = endPoint
        markerTujuan.setAnchor(Marker.ANCHOR_CENTER, Marker.ANCHOR_BOTTOM)
        markerTujuan.title = tujuanLabel
        markerTujuan.snippet = "${endPoint.latitude}, ${endPoint.longitude}"
        b.mapView.overlays.add(markerTujuan)
        arrayOverlay.add(markerTujuan)

        b.mapView.invalidate()
        val bbox = rutePolyline.bounds
        if (bbox != null) {
            b.mapView.zoomToBoundingBox(bbox, true, 80)
        }
    }

    private fun fetchOsrmGeoJsonFallback(start: GeoPoint, end: GeoPoint): Triple<List<GeoPoint>, Double, Long>? {
        return try {
            val urlStr = "https://router.project-osrm.org/route/v1/driving/" +
                "${start.longitude},${start.latitude};${end.longitude},${end.latitude}" +
                "?overview=full&geometries=geojson"
            val conn = (URL(urlStr).openConnection() as HttpURLConnection).apply {
                requestMethod = "GET"
                connectTimeout = 10000
                readTimeout = 10000
                setRequestProperty("User-Agent", "pesenhub/jenggirat/1.0")
            }
            try {
                if (conn.responseCode !in 200..299) return null
                val body = BufferedReader(InputStreamReader(conn.inputStream)).use { it.readText() }
                val root = JSONObject(body)
                if (root.optString("code") != "Ok") return null
                val route = root.getJSONArray("routes").getJSONObject(0)
                val distKm = route.getDouble("distance") / 1000.0
                val durSec = route.getDouble("duration").toLong()
                val coords = route.getJSONObject("geometry").getJSONArray("coordinates")
                val points = ArrayList<GeoPoint>(coords.length())
                for (i in 0 until coords.length()) {
                    val pt = coords.getJSONArray(i)
                    points.add(GeoPoint(pt.getDouble(1), pt.getDouble(0)))
                }
                if (points.isEmpty()) null else Triple(points, distKm, durSec)
            } finally {
                conn.disconnect()
            }
        } catch (_: Exception) {
            null
        }
    }

    private fun cekIzinLokasiDanMuat() {
        if (ActivityCompat.checkSelfPermission(this, Manifest.permission.ACCESS_FINE_LOCATION) != PackageManager.PERMISSION_GRANTED &&
            ActivityCompat.checkSelfPermission(this, Manifest.permission.ACCESS_COARSE_LOCATION) != PackageManager.PERMISSION_GRANTED
        ) {
            ActivityCompat.requestPermissions(
                this,
                arrayOf(Manifest.permission.ACCESS_FINE_LOCATION, Manifest.permission.ACCESS_COARSE_LOCATION),
                102
            )
        } else {
            ambilLokasiGps()
        }
    }

    private fun ambilLokasiGps() {
        if (ActivityCompat.checkSelfPermission(this, Manifest.permission.ACCESS_FINE_LOCATION) != PackageManager.PERMISSION_GRANTED &&
            ActivityCompat.checkSelfPermission(this, Manifest.permission.ACCESS_COARSE_LOCATION) != PackageManager.PERMISSION_GRANTED
        ) {
            Toast.makeText(this, "Izin lokasi diperlukan untuk fitur GPS", Toast.LENGTH_SHORT).show()
            return
        }

        fusedLocationClient.getCurrentLocation(Priority.PRIORITY_HIGH_ACCURACY, null)
            .addOnSuccessListener { freshLoc: Location? ->
                if (freshLoc != null) {
                    tampilkanLokasiUser(freshLoc)
                } else {
                    fusedLocationClient.lastLocation.addOnSuccessListener { lastLoc: Location? ->
                        if (lastLoc != null) {
                            tampilkanLokasiUser(lastLoc)
                        } else {
                            b.txJarakInfo.text = "Koordinat GPS belum tersedia (pastikan GPS menyala)"
                        }
                    }
                }
            }
    }

    private fun tampilkanLokasiUser(location: Location) {
        currentLat = location.latitude
        currentLng = location.longitude
        val userPoint = GeoPoint(currentLat, currentLng)

        if (markerUser == null) {
            markerUser = Marker(b.mapView).apply {
                title = "Posisi Saya (GPS)"
                snippet = "Akurasi: ${location.accuracy} meter"
                setAnchor(Marker.ANCHOR_CENTER, Marker.ANCHOR_BOTTOM)
            }
            b.mapView.overlays.add(markerUser)
        }

        markerUser?.position = userPoint
        b.mapView.controller.animateTo(userPoint)
        b.mapView.controller.setZoom(16.5)
        b.mapView.invalidate()

        val jarakMeter = location.distanceTo(Location("outlet").apply {
            latitude = outletPoint.latitude
            longitude = outletPoint.longitude
        })
        val strJarak = if (jarakMeter >= 1000) "%.2f km".format(jarakMeter / 1000) else "${jarakMeter.toInt()} meter"
        b.txJarakInfo.text = "GPS Aktif: %.5f, %.5f | Jarak lurus: $strJarak".format(currentLat, currentLng)
    }

    override fun onResume() {
        super.onResume()
        b.mapView.onResume()
    }

    override fun onPause() {
        super.onPause()
        b.mapView.onPause()
    }

    override fun onRequestPermissionsResult(requestCode: Int, permissions: Array<out String>, grantResults: IntArray) {
        super.onRequestPermissionsResult(requestCode, permissions, grantResults)
        if (requestCode == 102 && grantResults.isNotEmpty() && grantResults[0] == PackageManager.PERMISSION_GRANTED) {
            ambilLokasiGps()
        }
    }
}
