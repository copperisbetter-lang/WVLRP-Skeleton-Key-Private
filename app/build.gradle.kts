plugins { id("com.android.application"); id("org.jetbrains.kotlin.android") }

android {
    namespace = "com.wvlrp.huntvisionprobe"
    compileSdk = 35
    defaultConfig { applicationId = "com.wvlrp.huntvisionprobe"; minSdk = 26; targetSdk = 35; versionCode = 15; versionName = "15-native-live-decoder" }
    compileOptions {
        sourceCompatibility = JavaVersion.VERSION_17
        targetCompatibility = JavaVersion.VERSION_17
    }
    kotlinOptions { jvmTarget = "17" }
}
