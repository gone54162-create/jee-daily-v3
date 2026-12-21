from pathlib import Path
p=Path("app/src/main/java/com/jeedaily/v3/CadenceAccessibilityService.java")
s=p.read_text()
s=s.replace(
    "public class CadenceAccessibilityService extends AccessibilityService {",
    "public class CadenceAccessibilityService extends AccessibilityService {\n    private android.view.View activeBlockOverlay;",
    1
)
s=s.replace(
    "        String foreground = event.getPackageName().toString();",
    "        String foreground = event.getPackageName().toString();\n        if(foreground.equals(getPackageName())){if(!CadenceStore.focusActive(this))removeOverlayBlock();return;}",
    1
)
old = """            } else {
                Intent block = new Intent(this, CadenceBlockedActivity.class);
                block.putExtra("blocked_app", foreground);
                if(surface!=null) block.putExtra("blocked_surface",surface);
                block.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK | Intent.FLAG_ACTIVITY_CLEAR_TOP | Intent.FLAG_ACTIVITY_SINGLE_TOP);
                startActivity(block);
            }
"""
new = """            } else {
                if(!showOverlayBlock(foreground,surface)){
                    Intent block = new Intent(this, CadenceBlockedActivity.class);
                    block.putExtra("blocked_app", foreground);
                    if(surface!=null) block.putExtra("blocked_surface",surface);
                    block.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK | Intent.FLAG_ACTIVITY_CLEAR_TOP | Intent.FLAG_ACTIVITY_SINGLE_TOP);
                    startActivity(block);
                }
            }
"""
if old not in s:
    raise SystemExit("Cadence blocked-activity branch was not found")
s=s.replace(old,new,1)
p.write_text(s)
print("Cadence overlay lifecycle connected")
