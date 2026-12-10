from pathlib import Path
r=Path("runtime-source/app_pojavlauncher/src/main/java/net/kdt/pojavlaunch")
p=r/"CustomControlsActivity.java"; s=p.read_text()
if "OverlayLayoutEditor.attach" not in s:
 s=s.replace("import net.kdt.pojavlaunch.customcontrols.ControlData;","import net.kdt.pojavlaunch.customcontrols.ControlData;\nimport net.kdt.pojavlaunch.OverlayLayoutEditor;")
 a="\t\t\tmControlLayout.loadLayout(LauncherPreferences.PREF_DEFAULTCTRL_PATH);"
 if a not in s: raise SystemExit("editor load anchor missing")
 p.write_text(s.replace(a,a+"\n\t\t\tOverlayLayoutEditor.attach(this,mControlLayout);",1))
p=r/"OverlayLayoutEditor.java"
p.write_text(r'''package net.kdt.pojavlaunch;
import android.app.*;import android.content.*;import android.graphics.*;import android.view.*;import android.widget.*;import androidx.preference.PreferenceManager;
public final class OverlayLayoutEditor{
 static final String[] ids={"fps","battery","arrows","controls"},labels={"FPS counter","Controller battery","Inventory arrows","Touch controls"};
 static float dx,dy;
 public static void attach(Activity a,FrameLayout root){
  SharedPreferences pref=PreferenceManager.getDefaultSharedPreferences(a);
  for(int i=0;i<ids.length;i++){final String id=ids[i];TextView v=new TextView(a);v.setTag(id);v.setText(labels[i]);v.setTextColor(Color.WHITE);v.setTextSize(12);v.setTypeface(Typeface.MONOSPACE,1);v.setPadding(10,7,10,7);v.setBackgroundColor(0xAA151515);root.addView(v,new FrameLayout.LayoutParams(-2,-2));
   v.post(()->{v.setX(pref.getFloat("plt_overlay_"+id+"_x",iX(id))*root.getWidth());v.setY(pref.getFloat("plt_overlay_"+id+"_y",iY(id))*root.getHeight());});
   v.setOnTouchListener((w,e)->{if(e.getAction()==0){dx=e.getRawX()-w.getX();dy=e.getRawY()-w.getY();return true;}if(e.getAction()==2){float x=Math.max(0,Math.min(root.getWidth()-w.getWidth(),e.getRawX()-dx)),y=Math.max(0,Math.min(root.getHeight()-w.getHeight(),e.getRawY()-dy));w.setX(x);w.setY(y);pref.edit().putFloat("plt_overlay_"+id+"_x",x/Math.max(1,root.getWidth())).putFloat("plt_overlay_"+id+"_y",y/Math.max(1,root.getHeight())).apply();return true;}if(e.getAction()==1){SeekBar scale=new SeekBar(a);scale.setMax(150);scale.setProgress(50);new AlertDialog.Builder(a).setTitle("Resize "+id).setView(scale).setPositiveButton("Save",(d,z)->{float f=.5f+scale.getProgress()/100f;pref.edit().putFloat("plt_overlay_"+id+"_size",f).apply();w.setScaleX(f);w.setScaleY(f);}).setNegativeButton("Close",null).show();return true;}return true;});
  }
  Button reset=new Button(a);reset.setText("Reset overlay positions");FrameLayout.LayoutParams q=new FrameLayout.LayoutParams(-2,-2,Gravity.BOTTOM|Gravity.CENTER_HORIZONTAL);root.addView(reset,q);reset.setOnClickListener(v->{SharedPreferences.Editor ed=pref.edit();for(String id:ids)ed.remove("plt_overlay_"+id+"_x").remove("plt_overlay_"+id+"_y");ed.apply();for(String id:ids){View w=root.findViewWithTag(id);if(w!=null){w.setX(iX(id)*root.getWidth());w.setY(iY(id)*root.getHeight());}}});
 }
 static float iX(String s){return s.equals("fps")?.4f:s.equals("battery")?.7f:s.equals("arrows")?.35f:.05f;}
 static float iY(String s){return s.equals("fps")?.04f:s.equals("battery")?.04f:s.equals("arrows")?.88f:.7f;}
}''')
# Persist arrow location from the same editor coordinates.
p=r/"customcontrols/mouse/HotbarView.java";s=p.read_text()
a="        marginLayoutParams.leftMargin = (CallbackBridge.physicalWidth / 2) - (mWidth / 2);\n        marginLayoutParams.topMargin = CallbackBridge.physicalHeight - height;"
b='''        android.content.SharedPreferences op=androidx.preference.PreferenceManager.getDefaultSharedPreferences(getContext());
        float ox=op.getFloat("plt_overlay_arrows_x",-1f),oy=op.getFloat("plt_overlay_arrows_y",-1f);
        marginLayoutParams.leftMargin=ox<0?(CallbackBridge.physicalWidth/2)-(mWidth/2):(int)(ox*CallbackBridge.physicalWidth);
        marginLayoutParams.topMargin=oy<0?CallbackBridge.physicalHeight-height:(int)(oy*CallbackBridge.physicalHeight);'''
if "plt_overlay_arrows_x" not in s:
 if a not in s: raise SystemExit("hotbar position anchor missing")
 p.write_text(s.replace(a,b,1))
print("Overlay editor patch applied")
