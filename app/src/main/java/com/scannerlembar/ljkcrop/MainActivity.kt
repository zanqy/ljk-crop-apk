package com.scannerlembar.ljkcrop

import android.annotation.SuppressLint
import android.app.Activity
import android.content.ContentValues
import android.content.Intent
import android.net.Uri
import android.os.Build
import android.os.Bundle
import android.os.Environment
import android.provider.MediaStore
import android.util.Base64
import android.view.Gravity
import android.view.ViewGroup
import android.webkit.JavascriptInterface
import android.webkit.ValueCallback
import android.webkit.WebChromeClient
import android.webkit.WebResourceError
import android.webkit.WebResourceRequest
import android.webkit.WebView
import android.webkit.WebViewClient
import android.widget.Button
import android.widget.FrameLayout
import android.widget.ProgressBar
import android.widget.TextView
import android.widget.Toast

class MainActivity : Activity() {
    companion object {
        private const val REQ_FILE = 1001
        private const val ASSET_URL = "file:///android_asset/index.html"
    }

    private lateinit var root: FrameLayout
    private lateinit var web: WebView
    private lateinit var loading: ProgressBar
    private var filePathCallback: ValueCallback<Array<Uri>>? = null
    private var errorView: ViewGroup? = null

    @SuppressLint("SetJavaScriptEnabled")
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)

        root = FrameLayout(this)
        web = WebView(this).apply {
            layoutParams = FrameLayout.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT,
                ViewGroup.LayoutParams.MATCH_PARENT,
            )
        }
        loading = ProgressBar(this).apply {
            isIndeterminate = true
            layoutParams = FrameLayout.LayoutParams(
                ViewGroup.LayoutParams.WRAP_CONTENT,
                ViewGroup.LayoutParams.WRAP_CONTENT,
                Gravity.CENTER,
            )
        }
        root.addView(web)
        root.addView(loading)
        setContentView(root)

        web.settings.apply {
            javaScriptEnabled = true
            allowFileAccess = true
            allowContentAccess = true
            domStorageEnabled = true
            @Suppress("DEPRECATION")
            allowFileAccessFromFileURLs = true
        }

        web.addJavascriptInterface(object {
            @JavascriptInterface
            fun saveZip(base64: String, name: String): String = saveZipToDownloads(base64, name)
        }, "AndroidZip")

        web.webChromeClient = object : WebChromeClient() {
            override fun onShowFileChooser(
                view: WebView?,
                callback: ValueCallback<Array<Uri>>?,
                params: FileChooserParams?,
            ): Boolean {
                filePathCallback?.onReceiveValue(null)
                filePathCallback = callback
                val intent = (params?.createIntent() ?: Intent(Intent.ACTION_OPEN_DOCUMENT)).apply {
                    type = "image/*"
                    putExtra(Intent.EXTRA_ALLOW_MULTIPLE, true)
                    addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION)
                    addFlags(Intent.FLAG_GRANT_PERSISTABLE_URI_PERMISSION)
                }
                return try {
                    startActivityForResult(Intent.createChooser(intent, "Pilih foto LJK"), REQ_FILE)
                    true
                } catch (e: Exception) {
                    Toast.makeText(this@MainActivity, "Tidak bisa membuka pemilih foto: ${e.message}", Toast.LENGTH_LONG).show()
                    callback?.onReceiveValue(null)
                    filePathCallback = null
                    false
                }
            }
        }

        web.webViewClient = object : WebViewClient() {
            override fun onPageFinished(view: WebView?, url: String?) {
                loading.visibility = android.view.View.GONE
                removeErrorView()
            }

            override fun onReceivedError(
                view: WebView?,
                request: WebResourceRequest?,
                error: WebResourceError?,
            ) {
                if (request?.isForMainFrame == true) {
                    showError("Halaman alat gagal dimuat: ${error?.description ?: "error tidak diketahui"}")
                }
            }
        }

        if (savedInstanceState == null) web.loadUrl(ASSET_URL)
        else web.restoreState(savedInstanceState)
    }

    override fun onActivityResult(requestCode: Int, resultCode: Int, data: Intent?) {
        if (requestCode == REQ_FILE) {
            val callback = filePathCallback ?: return
            filePathCallback = null
            var uris: Array<Uri>? = null
            data?.clipData?.let { clip ->
                uris = Array(clip.itemCount) { clip.getItemAt(it).uri }
            }
            if (uris == null && data?.data != null) uris = arrayOf(data.data!!)
            uris?.forEach { uri ->
                try {
                    contentResolver.takePersistableUriPermission(
                        uri,
                        Intent.FLAG_GRANT_READ_URI_PERMISSION,
                    )
                } catch (_: Exception) {
                }
            }
            callback.onReceiveValue(uris)
            return
        }
        super.onActivityResult(requestCode, resultCode, data)
    }

    override fun onSaveInstanceState(outState: Bundle) {
        super.onSaveInstanceState(outState)
        if (::web.isInitialized) web.saveState(outState)
    }

    @Deprecated("Deprecated in Java")
    override fun onBackPressed() {
        if (::web.isInitialized && web.canGoBack()) web.goBack() else super.onBackPressed()
    }

    private fun showError(message: String) {
        removeErrorView()
        val box = FrameLayout(this).apply {
            layoutParams = FrameLayout.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT,
                ViewGroup.LayoutParams.MATCH_PARENT,
            )
            setBackgroundColor(0xE60D1319.toInt())
        }
        val tv = TextView(this).apply {
            text = "$message\n\nAlat ini memakai halaman lokal, jadi tidak perlu internet."
            setTextColor(0xFFE9EEF4.toInt())
            textSize = 15f
            gravity = Gravity.CENTER
            layoutParams = FrameLayout.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT,
                ViewGroup.LayoutParams.WRAP_CONTENT,
                Gravity.CENTER,
            ).apply { setMargins(40, 0, 40, 160) }
        }
        val btn = Button(this).apply {
            text = "Coba lagi"
            layoutParams = FrameLayout.LayoutParams(
                ViewGroup.LayoutParams.WRAP_CONTENT,
                ViewGroup.LayoutParams.WRAP_CONTENT,
                Gravity.CENTER,
            ).apply { setMargins(0, 180, 0, 0) }
            setOnClickListener {
                removeErrorView()
                loading.visibility = android.view.View.VISIBLE
                web.loadUrl(ASSET_URL)
            }
        }
        box.addView(tv)
        box.addView(btn)
        root.addView(box)
        errorView = box
        loading.visibility = android.view.View.GONE
    }

    private fun removeErrorView() {
        errorView?.let { root.removeView(it) }
        errorView = null
    }

    private fun saveZipToDownloads(base64: String, name: String): String {
        return try {
            val bytes = Base64.decode(base64, Base64.DEFAULT)
        val safeName = name.replace(Regex("[^A-Za-z0-9._-]"), "_")
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.Q) {
            val values = ContentValues().apply {
                put(MediaStore.Downloads.DISPLAY_NAME, safeName)
                put(MediaStore.Downloads.MIME_TYPE, "application/zip")
                put(MediaStore.Downloads.RELATIVE_PATH, Environment.DIRECTORY_DOWNLOADS + "/LJKCrop")
            }
            val uri = contentResolver.insert(MediaStore.Downloads.EXTERNAL_CONTENT_URI, values)
                ?: return ""
            contentResolver.openOutputStream(uri)?.use { it.write(bytes) } ?: return ""
            "Downloads/LJKCrop/$safeName"
        } else {
            @Suppress("DEPRECATION")
            val dir = java.io.File(getExternalFilesDir(Environment.DIRECTORY_DOWNLOADS), "LJKCrop")
            if (!dir.exists()) dir.mkdirs()
            val file = java.io.File(dir, safeName)
            file.writeBytes(bytes)
            file.absolutePath
        }
    } catch (e: Exception) {
        "" 
    }
}
}
