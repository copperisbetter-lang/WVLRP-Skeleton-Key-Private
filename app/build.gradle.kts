plugins { id("com.android.application"); id("org.jetbrains.kotlin.android") }

android {
    namespace = "com.wvlrp.huntvisionprobe"
    compileSdk = 35
    defaultConfig {
        applicationId = "com.wvlrp.huntvisionprobe"
        minSdk = 26
        targetSdk = 35
        versionCode = 17
        versionName = "0.5-ivy-hevc-camera-id"
    }
    compileOptions {
        sourceCompatibility = JavaVersion.VERSION_17
        targetCompatibility = JavaVersion.VERSION_17
    }
    kotlinOptions { jvmTarget = "17" }
}
