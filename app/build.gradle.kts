plugins { id("com.android.application"); id("org.jetbrains.kotlin.android") }

android {
    namespace = "com.wvlrp.huntvisionprobe"
    compileSdk = 35

    defaultConfig {
        applicationId = "com.wvlrp.huntvisionprobe.matrix061"
        minSdk = 26
        targetSdk = 35
        versionCode = 19
        versionName = "0.6.1-ivy-video-matrix-no-conflict"
    }

    compileOptions {
        sourceCompatibility = JavaVersion.VERSION_17
        targetCompatibility = JavaVersion.VERSION_17
    }
    kotlinOptions { jvmTarget = "17" }
}
