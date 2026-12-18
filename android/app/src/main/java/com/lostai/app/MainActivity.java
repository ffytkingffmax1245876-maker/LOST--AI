package com.lostai.app;

import android.app.Activity;
import android.os.Bundle;
import android.content.Intent;
import android.content.pm.PackageManager;
import android.net.Uri;
import android.speech.RecognizerIntent;
import android.speech.tts.TextToSpeech;
import android.speech.tts.Voice;
import android.webkit.WebView;
import android.webkit.WebViewClient;
import android.webkit.WebSettings;
import android.webkit.JavascriptInterface;
import android.Manifest;
import android.content.ContentUris;
import android.database.Cursor;
import android.provider.ContactsContract;
import android.widget.Toast;

import org.json.JSONObject;

import java.util.Locale;
import java.util.ArrayList;

public class MainActivity extends Activity {

    private WebView web;
    private TextToSpeech tts;

    private static final int SPEECH_CODE = 1001;
    private static final int CONTACT_CODE = 1002;
    private static final int AUDIO_PERMISSION = 1003;

    private String speechLanguage = "hi-IN";

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);

        web = new WebView(this);

        WebSettings settings = web.getSettings();
        settings.setJavaScriptEnabled(true);
        settings.setDomStorageEnabled(true);

        web.addJavascriptInterface(this, "Android");
        web.setWebViewClient(new WebViewClient());

        setContentView(web);

        web.loadUrl("file:///android_asset/index.html");

        tts = new TextToSpeech(this, status -> {
            if (status == TextToSpeech.SUCCESS) {
                selectVoice("hi-IN");
            }
        });
    }

    private void selectVoice(String language) {
        if (tts == null) return;

        Locale locale;
        if (language.startsWith("as")) {
            locale = new Locale("as", "IN");
        } else if (language.startsWith("en")) {
            locale = new Locale("en", "IN");
        } else {
            locale = new Locale("hi", "IN");
        }

        int result = tts.setLanguage(locale);
        if (result == TextToSpeech.LANG_MISSING_DATA ||
            result == TextToSpeech.LANG_NOT_SUPPORTED) {
            return;
        }

        Voice selected = null;
        for (Voice voice : tts.getVoices()) {
            if (!voice.getLocale().getLanguage().equals(locale.getLanguage())) {
                continue;
            }

            String name = voice.getName().toLowerCase(Locale.ROOT);
            if (name.contains("female") || name.contains("woman")) {
                selected = voice;
                break;
            }
            if (selected == null && !voice.isNetworkConnectionRequired()) {
                selected = voice;
            }
        }

        if (selected != null) {
            tts.setVoice(selected);
        }

        tts.setSpeechRate(0.90f);
        tts.setPitch(1.08f);
    }

    @JavascriptInterface
    public void speak(String text, String language) {
        runOnUiThread(() -> {
            if (tts == null || text == null || text.trim().isEmpty()) return;

            selectVoice(language);

            tts.speak(
                text,
                TextToSpeech.QUEUE_FLUSH,
                null,
                "LOST_AI"
            );
        });
    }

    @JavascriptInterface
    public void startListening(String language) {
        speechLanguage = language;

        runOnUiThread(() -> {
            if (checkSelfPermission(Manifest.permission.RECORD_AUDIO)
                != PackageManager.PERMISSION_GRANTED) {

                requestPermissions(
                    new String[]{Manifest.permission.RECORD_AUDIO},
                    AUDIO_PERMISSION
                );

            } else {
                launchSpeech();
            }
        });
    }

    private void launchSpeech() {
        try {
            Intent intent =
                new Intent(RecognizerIntent.ACTION_RECOGNIZE_SPEECH);

            intent.putExtra(
                RecognizerIntent.EXTRA_LANGUAGE_MODEL,
                RecognizerIntent.LANGUAGE_MODEL_FREE_FORM
            );

            intent.putExtra(
                RecognizerIntent.EXTRA_LANGUAGE,
                speechLanguage
            );

            intent.putExtra(
                RecognizerIntent.EXTRA_PREFER_OFFLINE,
                true
            );

            intent.putExtra(
                RecognizerIntent.EXTRA_MAX_RESULTS,
                1
            );

            startActivityForResult(intent, SPEECH_CODE);

        } catch (Exception e) {
            Toast.makeText(
                this,
                "Speech recognition unavailable",
                Toast.LENGTH_SHORT
            ).show();
        }
    }

    @Override
    public void onRequestPermissionsResult(
        int requestCode,
        String[] permissions,
        int[] grantResults
    ) {
        super.onRequestPermissionsResult(
            requestCode, permissions, grantResults
        );

        if (requestCode == AUDIO_PERMISSION &&
            grantResults.length > 0 &&
            grantResults[0] == PackageManager.PERMISSION_GRANTED) {

            launchSpeech();
        }
    }

    @JavascriptInterface
    public void openApp(String app) {
        runOnUiThread(() -> {
            String packageName = "";

            switch (app.toLowerCase()) {
                case "whatsapp":
                    packageName = "com.whatsapp";
                    break;

                case "youtube":
                    packageName = "com.google.android.youtube";
                    break;

                case "chrome":
                    packageName = "com.android.chrome";
                    break;
            }

            if (!packageName.isEmpty()) {
                Intent launch =
                    getPackageManager().getLaunchIntentForPackage(
                        packageName
                    );

                if (launch != null) {
                    startActivity(launch);
                } else {
                    Toast.makeText(
                        this,
                        "App installed nahi hai",
                        Toast.LENGTH_SHORT
                    ).show();
                }
            }
        });
    }

    @JavascriptInterface
    public void playMusic() {
        runOnUiThread(() -> {
            try {
                Intent intent = Intent.makeMainSelectorActivity(
                    Intent.ACTION_MAIN,
                    Intent.CATEGORY_APP_MUSIC
                );

                startActivity(intent);

            } catch (Exception e) {
                openApp("youtube");
            }
        });
    }

    @JavascriptInterface
    public void pickContact() {
        runOnUiThread(() -> {
            Intent intent = new Intent(
                Intent.ACTION_PICK,
                ContactsContract.CommonDataKinds.Phone.CONTENT_URI
            );

            startActivityForResult(intent, CONTACT_CODE);
        });
    }

    @Override
    protected void onActivityResult(
        int requestCode,
        int resultCode,
        Intent data
    ) {
        super.onActivityResult(requestCode, resultCode, data);

        if (resultCode != RESULT_OK || data == null) return;

        if (requestCode == SPEECH_CODE) {
            ArrayList<String> results =
                data.getStringArrayListExtra(
                    RecognizerIntent.EXTRA_RESULTS
                );

            if (results != null && !results.isEmpty()) {
                String text = results.get(0);

                try {
                    web.evaluateJavascript(
                        "window.onVoiceResult(" +
                        JSONObject.quote(text) + ")",
                        null
                    );
                } catch (Exception ignored) {}
            }
        }

        if (requestCode == CONTACT_CODE) {
            Uri uri = data.getData();

            if (uri != null) {
                try (Cursor cursor = getContentResolver().query(
                    uri,
                    new String[]{
                        ContactsContract.CommonDataKinds.Phone.NUMBER
                    },
                    null,
                    null,
                    null
                )) {
                    if (cursor != null && cursor.moveToFirst()) {
                        String number = cursor.getString(0);

                        Intent dial = new Intent(
                            Intent.ACTION_DIAL,
                            Uri.parse("tel:" + Uri.encode(number))
                        );

                        startActivity(dial);
                    }
                }
            }
        }
    }

    @Override
    public void onBackPressed() {
        if (web != null && web.canGoBack()) {
            web.goBack();
        } else {
            super.onBackPressed();
        }
    }

    @Override
    protected void onDestroy() {
        if (tts != null) {
            tts.stop();
            tts.shutdown();
        }

        if (web != null) {
            web.destroy();
        }

        super.onDestroy();
    }
}
