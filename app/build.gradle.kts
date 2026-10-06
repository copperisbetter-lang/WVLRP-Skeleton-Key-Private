plugins { id("com.android.application"); id("org.jetbrains.kotlin.android") }

android {
    namespace = "com.wvlrp.huntvisionprobe"
    compileSdk = 35

    signingConfigs {
        create("wvlrpStable") {
            storeFile = rootProject.file("app/wvlrp-stable.keystore")
            storePassword = "wvlrpbridge"
            keyAlias = "wvlrpbridge"
            keyPassword = "wvlrpbridge"
        }
    }

    defaultConfig {
        applicationId = "com.wvlrp.huntvisionprobe.matrixstable"
        minSdk = 26
        targetSdk = 35
        versionCode = 20
        versionName = "0.6.2-ivy-video-matrix-stable"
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
