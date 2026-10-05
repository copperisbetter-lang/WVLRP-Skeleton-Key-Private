plugins {
    id("com.android.application")
}

android {
    namespace = "com.wvlrp.huntvisionbridge"
    compileSdk = 35

    signingConfigs {
        create("bridgeDebug") {
            storeFile = rootProject.file("signing/wvlrp-bridge.keystore")
            storePassword = "wvlrpbridge"
            keyAlias = "wvlrpbridge"
            keyPassword = "wvlrpbridge"
        }
    }

    defaultConfig {
        applicationId = "com.wvlrp.huntvisionbridge"
        minSdk = 24
        targetSdk = 35
        versionCode = 3
        versionName = "0.3.0"
        ndk {
            abiFilters += listOf("arm64-v8a")
        }
    }

    buildTypes {
        debug {
            signingConfig = signingConfigs.getByName("bridgeDebug")
        }
        release {
            isMinifyEnabled = false
            signingConfig = signingConfigs.getByName("bridgeDebug")
        }
    }

    compileOptions {
        sourceCompatibility = JavaVersion.VERSION_17
        targetCompatibility = JavaVersion.VERSION_17
    }
}
