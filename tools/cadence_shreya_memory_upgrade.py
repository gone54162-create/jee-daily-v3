from pathlib import Path

p=Path("app/src/main/java/com/jeedaily/v3/CadenceActivity.java")
s=p.read_text()

# Persist Shreya conversation and user-approved memory locally.
marker="    private String shreyaLocalReply(String raw){"
if marker not in s: raise SystemExit("Shreya reply insertion point missing")
helpers=r"""
    private android.content.SharedPreferences shreyaData(){
        return getSharedPreferences("cadence_shreya_private",MODE_PRIVATE);
    }
    private String shreyaConversationText(){
        try{
            org.json.JSONArray a=new org.json.JSONArray(shreyaData().getString("conversation","[]"));
            StringBuilder out=new StringBuilder();
            int start=Math.max(0,a.length()-24);
            for(int i=start;i<a.length();i++){
                org.json.JSONObject item=a.getJSONObject(i);
                out.append(item.optString("role").equals("user")?"You: ":"Shreya: ")
                   .append(item.optString("text")).append("\n\n");
            }
            return out.length()==0?"I'm here. No need to overthink the question, fr.":out.toString().trim();
        }catch(Exception e){return "I'm here. No need to overthink the question, fr.";}
    }
    private void shreyaSaveTurn(String question,String reply){
        try{
            android.content.SharedPreferences prefs=shreyaData();
            org.json.JSONArray a=new org.json.JSONArray(prefs.getString("conversation","[]"));
            a.put(new org.json.JSONObject().put("role","user").put("text",question).put("at",System.currentTimeMillis()));
            a.put(new org.json.JSONObject().put("role","assistant").put("text",reply).put("at",System.currentTimeMillis()));
            while(a.length()>80)a.remove(0);
            prefs.edit().putString("conversation",a.toString()).apply();
        }catch(Exception ignored){}
    }
    private String shreyaMemory(){
        return shreyaData().getString("user_memory","");
    }
    private void shreyaClearConversation(){
        shreyaData().edit().remove("conversation").apply();
    }
    private void shreyaClearMemory(){
        shreyaData().edit().remove("user_memory").apply();
    }

"""
s=s.replace(marker,helpers+marker,1)

old='TextView answer=txt("I\'m here. No need to overthink the question, fr.",14,0xffe9e0f1,false);'
new='TextView answer=txt(shreyaConversationText(),13,0xffe9e0f1,false);'
if old not in s: raise SystemExit("conversation view insertion point missing")
s=s.replace(old,new,1)
old='send.setOnClickListener(v->{String q=input.getText().toString().trim();if(q.isEmpty())return;String a=shreyaLocalReply(q);answer.setText(a);speakShreya(a);input.setText("");});'
new='send.setOnClickListener(v->{String q=input.getText().toString().trim();if(q.isEmpty())return;String a=shreyaLocalReply(q);shreyaSaveTurn(q,a);answer.setText(shreyaConversationText());speakShreya(a);input.setText("");});'
if old not in s: raise SystemExit("send handler insertion point missing")
s=s.replace(old,new,1)

old='content.addView(mute,m(-1,dp(42),0,0,0,8));'
new=old+r'''
        TextView memoryTitle=txt("SHREYA MEMORY · THIS DEVICE",10,0xffd7b7ff,true);memoryTitle.setPadding(0,dp(14),0,dp(5));content.addView(memoryTitle);
        EditText memoryInput=new EditText(this);memoryInput.setMinLines(2);memoryInput.setMaxLines(4);memoryInput.setText(shreyaMemory());memoryInput.setHint("Optional: goals, preferences or things you want Shreya to remember");memoryInput.setTextColor(WHITE);memoryInput.setHintTextColor(MUTED);memoryInput.setPadding(dp(12),dp(10),dp(12),dp(10));memoryInput.setBackground(bg(0xff24212b,14));content.addView(memoryInput,m(-1,-2,0,0,0,6));
        TextView privacy=txt("Saved only on this device. It is not uploaded or shared.",10,MUTED,false);content.addView(privacy,m(-1,-2,0,0,0,5));
        Button saveMemory=button("Save my memory");saveMemory.setOnClickListener(v->{shreyaData().edit().putString("user_memory",memoryInput.getText().toString().trim()).apply();android.widget.Toast.makeText(this,"Memory saved on this device",android.widget.Toast.LENGTH_SHORT).show();});content.addView(saveMemory,m(-1,dp(40),0,0,0,6));
        Button clearHistory=button("Clear conversation history");clearHistory.setOnClickListener(v->new android.app.AlertDialog.Builder(this).setTitle("Clear Shreya history?").setMessage("This clears saved conversations on this device. Your saved memory is kept.").setNegativeButton("Cancel",null).setPositiveButton("Clear",(d,w)->{shreyaClearConversation();answer.setText(shreyaConversationText());}).show());content.addView(clearHistory,m(-1,dp(40),0,0,0,5));
        Button clearMemory=button("Clear saved memory");clearMemory.setOnClickListener(v->new android.app.AlertDialog.Builder(this).setTitle("Clear saved memory?").setMessage("Shreya will no longer use the notes you saved here.").setNegativeButton("Cancel",null).setPositiveButton("Clear",(d,w)->{shreyaClearMemory();memoryInput.setText("");}).show());content.addView(clearMemory,m(-1,dp(40),0,0,0,5));
'''
if old not in s: raise SystemExit("memory UI insertion point missing")
s=s.replace(old,new,1)

# Version bump for this incremental build.
g=Path("app/build.gradle")
gs=g.read_text()
gs=gs.replace("versionCode 29","versionCode 30").replace("versionName '1.28'","versionName '1.29'")
g.write_text(gs)
p.write_text(s)
print("Shreya local conversation and memory controls applied.")
