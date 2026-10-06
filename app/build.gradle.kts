plugins { id("com.android.application"); id("org.jetbrains.kotlin.android") }

android {
    namespace = "com.wvlrp.huntvisionprobe"
    compileSdk = 35

    signingConfigs {
        create("wvlrpStable") {
            storeFile = rootProject.file("huntvision-bridge/signing/wvlrp-bridge.keystore")
            storePassword = "wvlrpbridge"
            keyAlias = "wvlrpbridge"
            keyPassword = "wvlrpbridge"
        }
    }

    defaultConfig {
        applicationId = "com.wvlrp.huntvisionprobe.matrix"
        minSdk = 26
        targetSdk = 35
        versionCode = 19
        versionName = "0.6.1-ivy-video-matrix-stable"
    }

    buildTypes {
        debug {
            signingConfig = signingConfigs.getByName("wvlrpStable")
        }
        release {
            isMinifyEnabled = false
            signingConfig = signingConfigs.getByName("wvlrpStable")
        }
    }

    compileOptions {
        sourceCompatibility = JavaVersion.VERSION_17
        targetCompatibility = JavaVersion.VERSION_17
    }
    kotlinOptions { jvmTarget = "17" }
}
