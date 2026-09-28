plugins { id("com.android.application"); id("org.jetbrains.kotlin.android") }

android {
    namespace = "com.wvlrp.huntvisionprobe"
    compileSdk = 35
    defaultConfig { applicationId = "com.wvlrp.huntvisionprobe"; minSdk = 26; targetSdk = 35; versionCode = 14; versionName = "14-crash-isolated-pathway" }
    compileOptions {
        sourceCompatibility = JavaVersion.VERSION_17
        targetCompatibility = JavaVersion.VERSION_17
    }
    kotlinOptions { jvmTarget = "17" }
}
