from pathlib import Path
p=Path("app/src/main/java/com/jeedaily/v3/CadenceActivity.java")
s=p.read_text(encoding="utf-8")

# Rebuild the Focus stats dial with a square, centered viewport and bounded text.
s=s.replace('''        android.widget.FrameLayout gauge=new android.widget.FrameLayout(this);
        FocusProgressView ring=new FocusProgressView(this);ring.setProgress(progress);
        gauge.addView(ring,new android.widget.FrameLayout.LayoutParams(dp(210),dp(210),Gravity.CENTER));
        LinearLayout centre=new LinearLayout(this);centre.setOrientation(LinearLayout.VERTICAL);centre.setGravity(Gravity.CENTER);
        centre.addView(txt(centreLabel,9,MUTED,true));
        TextView value=txt(formatDuration(total),23,WHITE,true);value.setGravity(Gravity.CENTER);value.setSingleLine(true);value.setIncludeFontPadding(false);value.setMaxWidth(dp(170));
        value.setAutoSizeTextTypeUniformWithConfiguration(15,23,1,android.util.TypedValue.COMPLEX_UNIT_SP);
        centre.addView(value,m(-1,-2,0,5,0,3));
        centre.addView(txt(Math.round(progress*100)+"% OF "+formatDuration(goal),9,0xffd7c3ed,true));
        gauge.addView(centre,new android.widget.FrameLayout.LayoutParams(dp(178),dp(100),Gravity.CENTER));
        content.addView(gauge,m(-1,dp(218),0,0,0,4));''','''        android.widget.FrameLayout gauge=new android.widget.FrameLayout(this);
        gauge.setClipChildren(false);gauge.setClipToPadding(false);
        FocusProgressView ring=new FocusProgressView(this);ring.setProgress(progress);
        gauge.addView(ring,new android.widget.FrameLayout.LayoutParams(dp(214),dp(214),Gravity.CENTER));
        LinearLayout centre=new LinearLayout(this);centre.setOrientation(LinearLayout.VERTICAL);centre.setGravity(Gravity.CENTER);
        centre.setPadding(dp(4),dp(2),dp(4),dp(2));
        TextView centreTitle=txt(centreLabel,8,MUTED,true);centreTitle.setGravity(Gravity.CENTER);centreTitle.setSingleLine(true);centreTitle.setIncludeFontPadding(false);
        centre.addView(centreTitle,new LinearLayout.LayoutParams(-1,dp(15)));
        TextView value=txt(formatDuration(total),22,WHITE,true);value.setGravity(Gravity.CENTER);value.setTextAlignment(View.TEXT_ALIGNMENT_CENTER);value.setSingleLine(true);value.setIncludeFontPadding(false);value.setMaxWidth(dp(154));
        value.setAutoSizeTextTypeUniformWithConfiguration(14,22,1,android.util.TypedValue.COMPLEX_UNIT_SP);
        centre.addView(value,new LinearLayout.LayoutParams(-1,dp(34)));
        TextView goalLabel=txt(Math.round(progress*100)+"% OF "+formatDuration(goal),8,0xffd7c3ed,true);goalLabel.setGravity(Gravity.CENTER);goalLabel.setSingleLine(true);goalLabel.setIncludeFontPadding(false);
        centre.addView(goalLabel,new LinearLayout.LayoutParams(-1,dp(16)));
        gauge.addView(centre,new android.widget.FrameLayout.LayoutParams(dp(168),dp(72),Gravity.CENTER));
        content.addView(gauge,m(-1,dp(226),0,0,0,5));''',1)

# Custom, consistent target editor for daily/weekly Focus goals.
a=s.index('    private void editFocusGoal(boolean weekly) {')
b=s.index('    private void wireUiFeedback(View view) {',a)
s=s[:a]+'''    private android.graphics.drawable.GradientDrawable editorSurface(){
        android.graphics.drawable.GradientDrawable d=new android.graphics.drawable.GradientDrawable(
            android.graphics.drawable.GradientDrawable.Orientation.TOP_BOTTOM,
            new int[]{0xff292432,0xff19171f});
        d.setCornerRadius(dp(24));d.setStroke(dp(1),0xff51465e);return d;
    }
    private void styleEditorDialog(android.app.AlertDialog dialog){
        dialog.show();
        if(dialog.getWindow()!=null){
            dialog.getWindow().setBackgroundDrawable(new android.graphics.drawable.ColorDrawable(Color.TRANSPARENT));
            dialog.getWindow().addFlags(android.view.WindowManager.LayoutParams.FLAG_DIM_BEHIND);
            android.view.WindowManager.LayoutParams lp=dialog.getWindow().getAttributes();lp.dimAmount=.62f;dialog.getWindow().setAttributes(lp);
            int width=Math.min(getResources().getDisplayMetrics().widthPixels-dp(36),dp(420));
            dialog.getWindow().setLayout(width,android.view.WindowManager.LayoutParams.WRAP_CONTENT);
        }
        dialog.setCanceledOnTouchOutside(true);
    }
    private TextView editorAction(String label,boolean primary){
        TextView v=txt(label,12,primary?0xff17131d:WHITE,true);v.setGravity(Gravity.CENTER);v.setPadding(dp(12),0,dp(12),0);
        v.setBackground(bg(primary?0xffc7afd9:0xff38323f,14));v.setClickable(true);v.setFocusable(true);return v;
    }
    private void editFocusGoal(boolean weekly) {
        int current=weekly?CadenceStore.weeklyGoalMinutes(this):CadenceStore.dailyGoalMinutes(this);
        LinearLayout panel=new LinearLayout(this);panel.setOrientation(LinearLayout.VERTICAL);panel.setPadding(dp(20),dp(20),dp(20),dp(18));panel.setBackground(editorSurface());
        panel.addView(txt("FOCUS TARGET  ·  "+(weekly?"WEEKLY":"DAILY"),9,0xffc9a9e5,true));
        TextView title=txt(weekly?"Weekly study target":"Daily study goal",21,WHITE,true);panel.addView(title,new LinearLayout.LayoutParams(-1,-2));
        panel.addView(txt(weekly?"Set the total focused study time for Monday to Sunday.":"Set the amount of focused study time you want to complete today.",11,MUTED,false),m(-1,-2,0,6,0,15));
        EditText input=edit("Hours");input.setInputType(android.text.InputType.TYPE_CLASS_NUMBER);input.setText(String.valueOf(Math.max(1,Math.round(current/60f))));
        input.setTextSize(25);input.setGravity(Gravity.CENTER);input.setSelectAllOnFocus(true);input.setBackground(bg(0xff34303d,15));
        panel.addView(input,m(-1,dp(62),0,0,0,6));
        TextView unit=txt("HOURS",9,0xffc7a6ef,true);unit.setGravity(Gravity.CENTER);panel.addView(unit,m(-1,-2,0,0,0,15));
        LinearLayout actions=new LinearLayout(this);actions.setGravity(Gravity.CENTER_VERTICAL);
        TextView cancel=editorAction("Cancel",false),save=editorAction("Save target",true);
        actions.addView(cancel,new LinearLayout.LayoutParams(0,dp(46),1));
        LinearLayout.LayoutParams saveLp=new LinearLayout.LayoutParams(0,dp(46),1);saveLp.setMargins(dp(9),0,0,0);actions.addView(save,saveLp);panel.addView(actions);
        android.app.AlertDialog dialog=new android.app.AlertDialog.Builder(this).setView(panel).create();
        cancel.setOnClickListener(v->dialog.dismiss());
        save.setOnClickListener(v->{try{int hours=Integer.parseInt(input.getText().toString().trim());if(hours<1||hours>(weekly?168:24)){input.setError(weekly?"Enter 1–168 hours":"Enter 1–24 hours");return;}if(weekly)CadenceStore.setWeeklyGoalMinutes(this,hours*60);else CadenceStore.setDailyGoalMinutes(this,hours*60);CadenceUiSounds.play(this,"save");dialog.dismiss();show("focus");}catch(Exception e){input.setError("Enter whole hours");}});
        styleEditorDialog(dialog);
    }

''' + s[b:]

# Rebuild Checklist target dialog with the same visual system.
a=s.index('    private void editJeeTarget(boolean lectures){')
b=s.index('    private void addJeeWeeklyStats(){',a)
s=s[:a]+'''    private void editJeeTarget(boolean lectures){
        int current=lectures?DailyData.lectureTarget(this):DailyData.target(this);
        LinearLayout panel=new LinearLayout(this);panel.setOrientation(LinearLayout.VERTICAL);panel.setPadding(dp(20),dp(20),dp(20),dp(18));panel.setBackground(editorSurface());
        panel.addView(txt("CHECKLIST  ·  DAILY TARGET",9,0xffc9a9e5,true));
        panel.addView(txt(lectures?"Lecture target":"Question target",21,WHITE,true));
        panel.addView(txt(lectures?"Choose how many lectures you aim to complete each day.":"Choose how many practice questions you aim to solve each day.",11,MUTED,false),m(-1,-2,0,6,0,15));
        EditText input=edit(lectures?"Lectures":"Questions");input.setInputType(android.text.InputType.TYPE_CLASS_NUMBER);
        input.setText(String.valueOf(current));input.setTextSize(25);input.setGravity(Gravity.CENTER);input.setSelectAllOnFocus(true);input.setBackground(bg(0xff34303d,15));
        panel.addView(input,m(-1,dp(62),0,0,0,6));
        TextView unit=txt(lectures?"LECTURES PER DAY":"QUESTIONS PER DAY",9,0xffc7a6ef,true);unit.setGravity(Gravity.CENTER);panel.addView(unit,m(-1,-2,0,0,0,15));
        LinearLayout actions=new LinearLayout(this);actions.setGravity(Gravity.CENTER_VERTICAL);
        TextView cancel=editorAction("Cancel",false),save=editorAction("Save target",true);
        actions.addView(cancel,new LinearLayout.LayoutParams(0,dp(46),1));LinearLayout.LayoutParams saveLp=new LinearLayout.LayoutParams(0,dp(46),1);saveLp.setMargins(dp(9),0,0,0);actions.addView(save,saveLp);panel.addView(actions);
        android.app.AlertDialog dialog=new android.app.AlertDialog.Builder(this).setView(panel).create();
        cancel.setOnClickListener(v->dialog.dismiss());
        save.setOnClickListener(v->{try{int n=Integer.parseInt(input.getText().toString().trim());if(n<1||n>1000){input.setError("Enter a target from 1 to 1000");return;}if(lectures)DailyData.setLectureTarget(this,n);else DailyData.setTarget(this,n);WidgetRefresh.update(this);CadenceUiSounds.play(this,"save");dialog.dismiss();show("jee_daily");}catch(Exception e){input.setError("Enter a whole number");}});
        styleEditorDialog(dialog);
    }
''' + s[b:]

# Rebuild per-app allowance modal: dark rounded surface, transparent system window,
# and matching hour/minute controls.
a=s.index('    private void showAppAllowanceDialog(String pkg){')
b=s.index('    private void addShortControlTile(',a)
s=s[:a]+'''    private void showAppAllowanceDialog(String pkg){
        int current=CadenceEnforcement.dailyLimitMinutes(this,pkg);
        android.widget.NumberPicker hours=new android.widget.NumberPicker(this);
        hours.setMinValue(0);hours.setMaxValue(12);hours.setWrapSelectorWheel(false);hours.setValue(Math.min(12,current/60));
        hours.setFormatter(v->String.format(java.util.Locale.US,"%02d",v));hours.setBackgroundColor(Color.TRANSPARENT);
        android.widget.NumberPicker minutes=new android.widget.NumberPicker(this);
        minutes.setMinValue(0);minutes.setMaxValue(59);minutes.setWrapSelectorWheel(false);minutes.setValue(current%60);
        minutes.setFormatter(v->String.format(java.util.Locale.US,"%02d",v));minutes.setBackgroundColor(Color.TRANSPARENT);
        for(android.widget.NumberPicker picker:new android.widget.NumberPicker[]{hours,minutes}){
            picker.setDescendantFocusability(android.widget.NumberPicker.FOCUS_BLOCK_DESCENDANTS);
            for(int i=0;i<picker.getChildCount();i++)if(picker.getChildAt(i) instanceof EditText)((EditText)picker.getChildAt(i)).setTextColor(WHITE);
        }
        LinearLayout panel=new LinearLayout(this);panel.setOrientation(LinearLayout.VERTICAL);panel.setPadding(dp(20),dp(20),dp(20),dp(18));panel.setBackground(editorSurface());
        panel.addView(txt("BLOCKS  ·  APP LIMIT",9,0xffc9a9e5,true));
        panel.addView(txt(appLabel(pkg)+" allowance",21,WHITE,true));
        panel.addView(txt("Choose the total time this app is allowed each day.",11,MUTED,false),m(-1,-2,0,6,0,15));
        LinearLayout pickerRow=new LinearLayout(this);pickerRow.setGravity(Gravity.CENTER);pickerRow.setOrientation(LinearLayout.HORIZONTAL);
        LinearLayout hourBox=new LinearLayout(this);hourBox.setOrientation(LinearLayout.VERTICAL);hourBox.setGravity(Gravity.CENTER);hourBox.setPadding(dp(7),dp(8),dp(7),dp(8));hourBox.setBackground(bg(0xff34303d,16));
        hourBox.addView(txt("HOURS",9,0xffc7a6ef,true));hourBox.addView(hours,new LinearLayout.LayoutParams(dp(105),dp(126)));
        LinearLayout minuteBox=new LinearLayout(this);minuteBox.setOrientation(LinearLayout.VERTICAL);minuteBox.setGravity(Gravity.CENTER);minuteBox.setPadding(dp(7),dp(8),dp(7),dp(8));minuteBox.setBackground(bg(0xff34303d,16));
        minuteBox.addView(txt("MINUTES",9,0xffc7a6ef,true));minuteBox.addView(minutes,new LinearLayout.LayoutParams(dp(105),dp(126)));
        pickerRow.addView(hourBox,new LinearLayout.LayoutParams(0,-2,1));LinearLayout.LayoutParams minuteLp=new LinearLayout.LayoutParams(0,-2,1);minuteLp.setMargins(dp(10),0,0,0);pickerRow.addView(minuteBox,minuteLp);
        panel.addView(pickerRow);TextView hint=txt("Minimum 5 minutes  ·  Maximum 12 hours",9,MUTED,false);hint.setGravity(Gravity.CENTER);panel.addView(hint,m(-1,-2,0,12,0,16));
        LinearLayout actions=new LinearLayout(this);actions.setGravity(Gravity.CENTER_VERTICAL);
        TextView cancel=editorAction("Cancel",false),save=editorAction("Save allowance",true);
        actions.addView(cancel,new LinearLayout.LayoutParams(0,dp(46),1));LinearLayout.LayoutParams saveLp=new LinearLayout.LayoutParams(0,dp(46),1);saveLp.setMargins(dp(9),0,0,0);actions.addView(save,saveLp);panel.addView(actions);
        android.app.AlertDialog dialog=new android.app.AlertDialog.Builder(this).setView(panel).create();
        cancel.setOnClickListener(v->dialog.dismiss());
        save.setOnClickListener(v->{int total=hours.getValue()*60+minutes.getValue();total=Math.max(5,Math.min(720,total));CadenceEnforcement.setDailyLimitMinutes(this,pkg,total);CadenceUiSounds.play(this,"save");dialog.dismiss();show("blocks");});
        styleEditorDialog(dialog);
    }

''' + s[b:]

p.write_text(s,encoding="utf-8")
print("Updated Focus dial alignment and rebuilt all three editors with a consistent rounded dark UI.")
