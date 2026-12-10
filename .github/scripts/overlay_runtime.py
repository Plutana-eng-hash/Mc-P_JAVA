from pathlib import Path
p=Path("runtime-source/app_pojavlauncher/src/main/java/net/kdt/pojavlaunch/MainActivity.java")
s=p.read_text()
if "pltBatteryOverlay" not in s:
    s=s.replace("    private FrameLayout contentFrame;", "    private FrameLayout contentFrame;\n    private TextView pltBatteryOverlay;\n    private final android.os.Handler pltBatteryHandler = new android.os.Handler(android.os.Looper.getMainLooper());")
    s=s.replace("import android.widget.Toast;", "import android.widget.Toast;\nimport android.widget.TextView;\nimport android.view.Gravity;\nimport android.graphics.Typeface;")
    anchor="        initLayout(R.layout.activity_basemain);"
    code="""        initLayout(R.layout.activity_basemain);
        android.content.SharedPreferences op=androidx.preference.PreferenceManager.getDefaultSharedPreferences(this);
        pltBatteryOverlay=new TextView(this); pltBatteryOverlay.setTextColor(Color.WHITE); pltBatteryOverlay.setTextSize(11);
        pltBatteryOverlay.setTypeface(Typeface.MONOSPACE,Typeface.BOLD); pltBatteryOverlay.setPadding(8,4,8,4); pltBatteryOverlay.setBackgroundColor(0x66000000);
        FrameLayout.LayoutParams bp=new FrameLayout.LayoutParams(-2,-2,Gravity.TOP|Gravity.START);
        bp.leftMargin=(int)(op.getFloat("plt_overlay_battery_x",.7f)*getResources().getDisplayMetrics().widthPixels);
        bp.topMargin=(int)(op.getFloat("plt_overlay_battery_y",.04f)*getResources().getDisplayMetrics().heightPixels);
        contentFrame.addView(pltBatteryOverlay,bp); pltBatteryOverlay.setVisibility(View.GONE);
        pltBatteryHandler.post(new Runnable(){ public void run(){
            boolean connected=false; int pct=-1;
            for(int id:InputDevice.getDeviceIds()){ InputDevice dev=InputDevice.getDevice(id);
                if(dev==null || (dev.getSources()&(InputDevice.SOURCE_GAMEPAD|InputDevice.SOURCE_JOYSTICK))==0) continue;
                connected=true;
                try { Object state=InputDevice.class.getMethod("getBatteryState").invoke(dev);
                    Object capacity=state.getClass().getMethod("getCapacity").invoke(state);
                    if(capacity instanceof Float) pct=Math.round(((Float)capacity)*100);
                } catch(Throwable ignored) {}
                if(pct>=0) break;
            }
            boolean visible=connected && !op.getBoolean("plt_overlay_battery_hidden",false);
            pltBatteryOverlay.setVisibility(visible?View.VISIBLE:View.GONE);
            if(visible) pltBatteryOverlay.setText(pct>=0?"Controller "+pct+"%":"Controller connected");
            pltBatteryHandler.postDelayed(this,2000);
        }});
"""
    if anchor not in s: raise SystemExit("MainActivity init anchor missing")
    s=s.replace(anchor,code,1)
    # Position the FPS overlay from the same layout-editor coordinates.
    s=s.replace("Gravity.TOP | Gravity.CENTER_HORIZONTAL);","Gravity.TOP | Gravity.LEFT);",1)
    s=s.replace("fpsParams.topMargin = (int) (8 * getResources().getDisplayMetrics().density);","fpsParams.topMargin = (int) (PreferenceManager.getDefaultSharedPreferences(this).getFloat(\"plt_overlay_fps_y\", .04f) * getResources().getDisplayMetrics().heightPixels);",1)
    s=s.replace("fpsParams.leftMargin = (int) (-24 * getResources().getDisplayMetrics().density);","fpsParams.leftMargin = (int) (PreferenceManager.getDefaultSharedPreferences(this).getFloat(\"plt_overlay_fps_x\", .4f) * getResources().getDisplayMetrics().widthPixels);",1)
    p.write_text(s)
print("Runtime battery and FPS placement configured")
