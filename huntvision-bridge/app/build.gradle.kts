plugins {
    id("com.android.application")
}

android {
    namespace = "com.wvlrp.huntvisionbridge"
    compileSdk = 35

    defaultConfig {
        applicationId = "com.wvlrp.huntvisionbridge"
        minSdk = 24
        targetSdk = 35
        versionCode = 4
        versionName = "0.4.0-huntvision-id"
    }

    buildTypes {
        release {
            isMinifyEnabled = false
        }
    }

    compileOptions {
        sourceCompatibility = JavaVersion.VERSION_17
        targetCompatibility = JavaVersion.VERSION_17
    }
}
