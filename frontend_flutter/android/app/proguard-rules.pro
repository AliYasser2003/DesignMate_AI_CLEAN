# Firebase and AndroidX keep rules
-keep class androidx.window.** { *; }
-dontwarn androidx.window.**

-keep class androidx.core.** { *; }
-dontwarn androidx.core.**

-keep class com.google.firebase.** { *; }
-dontwarn com.google.firebase.**

# Keep Flutter plugin classes
-keep class io.flutter.** { *; }

# Keep all annotations
-keepattributes *Annotation*

# Optional: disable obfuscation for debugging
-dontobfuscate
