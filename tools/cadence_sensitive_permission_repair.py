from pathlib import Path
import re

manifest=Path("app/src/main/AndroidManifest.xml")
m=manifest.read_text()
m2=re.sub(r'\s*<uses-permission android:name="android.permission.RECORD_AUDIO"\s*/>', '', m, count=1)
if m2==m:
    raise SystemExit("RECORD_AUDIO manifest permission not found; refusing silent no-op")
manifest.write_text(m2)

activity=Path("app/src/main/java/com/jeedaily/v3/CadenceActivity.java")
s=activity.read_text()
start=s.index("    private void startShreyaListening(EditText input,TextView answer,Button mic){")
end=s.index("\n    private void header(", start)
replacement="""    private void startShreyaListening(EditText input,TextView answer,Button mic){
        // Delegate speech capture to Android's selected speech-recognition app.
        // Cadence itself does not request or hold RECORD_AUDIO permission.
        if(!android.speech.SpeechRecognizer.isRecognitionAvailable(this)){
            answer.setText("Speech recognition isn't available on this device. You can keep typing.");
            return;
        }
        android.content.Intent intent=new android.content.Intent(android.speech.RecognizerIntent.ACTION_RECOGNIZE_SPEECH);
        intent.putExtra(android.speech.RecognizerIntent.EXTRA_LANGUAGE_MODEL,android.speech.RecognizerIntent.LANGUAGE_MODEL_FREE_FORM);
        intent.putExtra(android.speech.RecognizerIntent.EXTRA_LANGUAGE,"en-IN");
        intent.putExtra(android.speech.RecognizerIntent.EXTRA_LANGUAGE_PREFERENCE,"en-IN");
        intent.putExtra(android.speech.RecognizerIntent.EXTRA_PROMPT,"Speak to Shreya");
        intent.putExtra(android.speech.RecognizerIntent.EXTRA_MAX_RESULTS,1);
        try{
            startActivityForResult(intent,SHREYA_AUDIO_PERMISSION);
        }catch(android.content.ActivityNotFoundException e){
            answer.setText("No speech-recognition app is available. You can keep typing.");
        }
    }
"""
s=s[:start]+replacement+s[end:]
# Handle speech results before the existing document-picker guard (speech result has no data URI).
needle="""    @Override protected void onActivityResult(int requestCode,int resultCode,Intent data) {
        super.onActivityResult(requestCode,resultCode,data);
        if(resultCode!=RESULT_OK || data==null || data.getData()==null)return;"""
patched="""    @Override protected void onActivityResult(int requestCode,int resultCode,Intent data) {
        super.onActivityResult(requestCode,resultCode,data);
        if(requestCode==SHREYA_AUDIO_PERMISSION){
            if(resultCode==RESULT_OK && data!=null){
                java.util.ArrayList<String> spoken=data.getStringArrayListExtra(android.speech.RecognizerIntent.EXTRA_RESULTS);
                if(spoken!=null && !spoken.isEmpty()){
                    android.widget.Toast.makeText(this,"Speech captured. You can review and send it.",android.widget.Toast.LENGTH_SHORT).show();
                    // The conversation input remains editable; recognition is intentionally user-initiated.
                    if(shreyaVoiceInput!=null){shreyaVoiceInput.setText(spoken.get(0));shreyaVoiceInput.setSelection(shreyaVoiceInput.length());}
                }
            }
            return;
        }
        if(resultCode!=RESULT_OK || data==null || data.getData()==null)return;"""
# avoid introducing unknown shreyaVoiceInput field; replace with helper lookup through currently focused EditText
patched=patched.replace('if(shreyaVoiceInput!=null){shreyaVoiceInput.setText(spoken.get(0));shreyaVoiceInput.setSelection(shreyaVoiceInput.length());}',
'''android.view.View focused=getCurrentFocus();
                    if(focused instanceof EditText){EditText field=(EditText)focused;field.setText(spoken.get(0));field.setSelection(field.length());}''')
if needle not in s:
    raise SystemExit("onActivityResult anchor not found")
s=s.replace(needle,patched,1)
if "requestPermissions(new String[]{android.Manifest.permission.RECORD_AUDIO}" in s:
    raise SystemExit("Direct microphone permission request remains")
activity.write_text(s)

gradle=Path("app/build.gradle")
g=gradle.read_text()
g=re.sub(r'versionCode\s+\d+', 'versionCode 33', g, count=1)
g=re.sub(r"versionName\s+'[^']+'", "versionName '1.32'", g, count=1)
gradle.write_text(g)

# Ensure the user-initiated external recognizer flow remains and app no longer declares mic permission.
if 'ACTION_RECOGNIZE_SPEECH' not in activity.read_text() or 'RECORD_AUDIO' in manifest.read_text():
    raise SystemExit("Voice privacy verification failed")
print("Cadence mic permission removal + external recognizer delegation applied.")
