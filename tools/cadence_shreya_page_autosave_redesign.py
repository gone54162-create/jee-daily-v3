from pathlib import Path
import re

p = Path("app/src/main/java/com/jeedaily/v3/CadenceActivity.java")
s = p.read_text()
start = s.index("    private void renderShreyaAssistant(){")
end = s.index("\n    private android.content.SharedPreferences shreyaData(){", start)

new = r'''    private void renderShreyaAssistant(){
        nav.setVisibility(View.GONE);
        content.setPadding(dp(16),dp(12),dp(16),dp(18));

        LinearLayout page = new LinearLayout(this);
        page.setOrientation(LinearLayout.VERTICAL);

        LinearLayout hero = new LinearLayout(this);
        hero.setGravity(Gravity.CENTER_VERTICAL);
        hero.setPadding(dp(12),dp(10),dp(12),dp(10));
        hero.setBackground(bg(0xff211a2b,18));
        android.widget.FrameLayout art = shreyaAvatarFrame("listen",104,116);
        hero.addView(art,new LinearLayout.LayoutParams(dp(104),dp(116)));
        LinearLayout intro = new LinearLayout(this);
        intro.setOrientation(LinearLayout.VERTICAL);
        intro.setPadding(dp(10),0,0,0);
        intro.addView(txt("Your companion",10,0xffd7b7ff,true),m(-1,-2,0,0,0,5));
        TextView headline = txt("What's on your mind?",17,WHITE,true);
        intro.addView(headline,m(-1,-2,0,0,0,5));
        TextView sub = txt("Ask about Cadence, your routine or your progress.",11,0xffc9bfd3,false);
        sub.setLineSpacing(dp(2),1f);
        intro.addView(sub,m(-1,-2,0,0,0,7));
        intro.addView(txt("✦  VOICE COMPANION",9,0xffc7a6ef,true));
        hero.addView(intro,new LinearLayout.LayoutParams(0,-2,1));
        page.addView(hero,m(-1,-2,0,0,0,12));

        LinearLayout conversationCard = new LinearLayout(this);
        conversationCard.setOrientation(LinearLayout.VERTICAL);
        conversationCard.setPadding(dp(14),dp(12),dp(14),dp(12));
        conversationCard.setBackground(bg(0xff292232,17));
        LinearLayout conversationHeading = new LinearLayout(this);
        conversationHeading.setGravity(Gravity.CENTER_VERTICAL);
        TextView conversationIcon = txt("✧",17,0xffd7b7ff,true);
        conversationHeading.addView(conversationIcon,m(dp(25),-2,0,0,0,0));
        conversationHeading.addView(txt("CONVERSATION",10,0xffd7b7ff,true));
        View headingSpacer = new View(this);
        conversationHeading.addView(headingSpacer,new LinearLayout.LayoutParams(0,1,1));
        conversationHeading.addView(txt("SAVED AUTOMATICALLY",8,0xffa99ab8,true));
        conversationCard.addView(conversationHeading,m(-1,-2,0,0,0,9));
        TextView answer = txt(shreyaConversationText(),13,0xffeee7f4,false);
        answer.setLineSpacing(dp(3),1.02f);
        answer.setPadding(dp(2),dp(4),dp(2),dp(4));
        conversationCard.addView(answer,m(-1,-2,0,0,0,0));
        page.addView(conversationCard,m(-1,-2,0,0,0,12));

        EditText input = new EditText(this);
        input.setSingleLine(false);
        input.setMinLines(1);
        input.setMaxLines(4);
        input.setHint("Message Shreya in English or Hinglish…");
        input.setTextColor(WHITE);
        input.setHintTextColor(MUTED);
        input.setTextSize(14);
        input.setPadding(dp(14),dp(13),dp(14),dp(13));
        input.setBackground(bg(0xff24212b,15));
        page.addView(input,m(-1,-2,0,0,0,8));

        LinearLayout actions = new LinearLayout(this);
        actions.setGravity(Gravity.CENTER_VERTICAL);
        Button send = button("Send");
        Button mic = button("🎙  Speak");
        actions.addView(send,new LinearLayout.LayoutParams(0,dp(46),1));
        actions.addView(mic,new LinearLayout.LayoutParams(0,dp(46),1));
        page.addView(actions,m(-1,-2,0,0,0,14));

        LinearLayout memoryCard = new LinearLayout(this);
        memoryCard.setOrientation(LinearLayout.VERTICAL);
        memoryCard.setPadding(dp(14),dp(13),dp(14),dp(13));
        memoryCard.setBackground(bg(0xff211a2b,17));
        LinearLayout memoryHeading = new LinearLayout(this);
        memoryHeading.setGravity(Gravity.CENTER_VERTICAL);
        memoryHeading.addView(txt("✦",17,0xffd7b7ff,true),m(dp(25),-2,0,0,0,0));
        memoryHeading.addView(txt("SHREYA'S MEMORY",10,0xffd7b7ff,true));
        View memorySpacer = new View(this);
        memoryHeading.addView(memorySpacer,new LinearLayout.LayoutParams(0,1,1));
        memoryHeading.addView(txt("AUTO-SAVE ON",8,0xffc7a6ef,true));
        memoryCard.addView(memoryHeading,m(-1,-2,0,0,0,6));
        TextView memoryDescription = txt("Add your goals, preferences and useful context. Changes are saved as you type.",10,0xffbdb1c9,false);
        memoryDescription.setLineSpacing(dp(2),1f);
        memoryCard.addView(memoryDescription,m(-1,-2,0,0,0,8));

        EditText memoryInput = new EditText(this);
        memoryInput.setMinLines(3);
        memoryInput.setMaxLines(6);
        memoryInput.setText(shreyaMemory());
        memoryInput.setHint("Tell Shreya what matters to you…");
        memoryInput.setTextColor(WHITE);
        memoryInput.setHintTextColor(MUTED);
        memoryInput.setTextSize(13);
        memoryInput.setGravity(Gravity.TOP|Gravity.START);
        memoryInput.setPadding(dp(12),dp(11),dp(12),dp(11));
        memoryInput.setBackground(bg(0xff17131f,13));
        memoryCard.addView(memoryInput,m(-1,-2,0,0,0,8));
        TextView savedStatus = txt("✓  Saved privately on this device",9,0xffbda2df,true);
        memoryCard.addView(savedStatus,m(-1,-2,0,0,0,0));
        memoryInput.addTextChangedListener(new android.text.TextWatcher(){
            @Override public void beforeTextChanged(CharSequence s,int start,int count,int after){}
            @Override public void onTextChanged(CharSequence s,int start,int before,int count){
                shreyaData().edit().putString("user_memory",s.toString()).apply();
                savedStatus.setText("✓  Saved automatically");
            }
            @Override public void afterTextChanged(android.text.Editable e){}
        });
        page.addView(memoryCard,m(-1,-2,0,0,0,12));

        TextView privacy = txt("Your notes and conversation stay stored locally on this device.",9,MUTED,false);
        privacy.setGravity(Gravity.CENTER);
        page.addView(privacy,m(-1,-2,0,0,0,8));

        send.setOnClickListener(v->{
            String q=input.getText().toString().trim();
            if(q.isEmpty())return;
            String a=shreyaLocalReply(q);
            shreyaSaveTurn(q,a);
            answer.setText(shreyaConversationText());
            input.setText("");
            speakShreya(a);
        });
        mic.setOnClickListener(v->startShreyaListening(input,answer,mic));
        speakShreya("Hi, I'm Shreya. What's on your mind?");
        TextView close=txt("Back to Cadence  ›",11,MUTED,true);
        close.setGravity(Gravity.CENTER);
        close.setPadding(0,dp(13),0,dp(8));
        close.setOnClickListener(v->show("focus"));
        page.addView(close,m(-1,-2,0,0,0,2));

        content.addView(page,m(-1,-2,0,0,0,0));
    }
'''
s = s[:start] + new + s[end:]
if "Clear conversation history" in s or "Clear saved memory" in s or "Save my memory" in s:
    raise SystemExit("Old Shreya memory controls still present")
if "memoryInput.addTextChangedListener" not in s or "SAVED AUTOMATICALLY" not in s:
    raise SystemExit("Auto-save UI verification failed")
p.write_text(s)
