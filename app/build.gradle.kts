plugins { id("com.android.application"); id("org.jetbrains.kotlin.android") }

android {
    namespace = "com.wvlrp.huntvisionprobe"
    compileSdk = 35

    defaultConfig {
        applicationId = "com.wvlrp.huntvisionprobe.matrix080"
        minSdk = 26
        targetSdk = 35
        versionCode = 22
        versionName = "0.8-type1-fast-matrix"
    }

    compileOptions {
        sourceCompatibility = JavaVersion.VERSION_17
        targetCompatibility = JavaVersion.VERSION_17
    }
    kotlinOptions { jvmTarget = "17" }
}
