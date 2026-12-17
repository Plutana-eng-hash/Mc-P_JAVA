package com.pltjava.launcher;

import android.app.Activity;
import android.app.AlertDialog;
import android.os.Bundle;
import android.content.Intent;
import android.net.Uri;
import android.provider.DocumentsContract;
import android.database.Cursor;
import android.view.Gravity;
import android.view.View;
import android.widget.*;
import android.graphics.Color;
import android.graphics.Typeface;
import org.json.*;
import java.io.*;
import java.net.*;
import java.security.MessageDigest;
import java.util.*;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;

public class MainActivity extends Activity {
    private static final String MANIFEST = "https://piston-meta.mojang.com/mc/game/version_manifest_v2.json";
    private static final String GIST = "https://gist.githubusercontent.com/cliffano/77a982a7503669c3e1acb0a0cf6127e9/raw/5366d684179f1b7def5bc0cc0b322497d4aad976/minecraft-server-jar-downloads.md";
    private final ExecutorService io = Executors.newSingleThreadExecutor();
    private final ArrayList<JSONObject> versions = new ArrayList<>();
    private Spinner versionSpinner;
    private EditText username;
    private TextView status, installed, log;
    private ProgressBar progress;
    private int memoryMb = 2048;
    private String filter = "release";
    private Spinner presetSpinner, prioritySpinner;
    private TextView deviceInfo, performanceSummary, memoryLabel;
    private SeekBar memoryBar, renderDistanceBar, particleBar;
    private CheckBox fastBox, cloudBox, smoothBox, animationBox;
    private int totalRamMb = 2048, cpuCores = 2, maxMemoryMb = 2048;
    private int renderDistance = 8, particleLevel = 1;
    private String performancePreset = "Balanced", performancePriority = "Balanced";
    private boolean fastGraphics = true, clouds = false, smoothLighting = false, reducedAnimations = true;
    private static final int REQUEST_IMPORT_FOLDER = 4107;

    @Override public void onCreate(Bundle state) {
        super.onCreate(state);
        getWindow().setStatusBarColor(Color.rgb(12,16,25));
        getWindow().setNavigationBarColor(Color.rgb(12,16,25));
        buildUi();
        loadSaved();
        refreshInstalled();
        fetchVersions();
    }

    private int dp(float v) { return (int)(v * getResources().getDisplayMetrics().density + .5f); }
    private TextView text(String value, int size, int color) {
        TextView t = new TextView(this); t.setText(value); t.setTextSize(size); t.setTextColor(color); return t;
    }
    private LinearLayout column() {
        LinearLayout l = new LinearLayout(this); l.setOrientation(LinearLayout.VERTICAL);
        l.setPadding(dp(18),dp(12),dp(18),dp(12)); return l;
    }
    private void buildUi() {
        ScrollView scroll = new ScrollView(this);
        LinearLayout root = column(); root.setBackgroundColor(Color.rgb(12,16,25));
        scroll.setBackgroundColor(Color.rgb(12,16,25)); scroll.addView(root); setContentView(scroll);

        TextView brand = text("Plt-JAVA", 30, Color.WHITE); brand.setTypeface(null, Typeface.BOLD);
        root.addView(brand);
        TextView sub = text("MINECRAFT JAVA • ANDROID LAUNCHER", 11, Color.rgb(112,190,255));
        root.addView(sub);
        root.addView(gap(18));
        TextView profileTitle = text("PLAYER PROFILE",12,Color.LTGRAY); root.addView(profileTitle);
        username = new EditText(this); username.setSingleLine(true); username.setHint("Username (offline display profile)");
        username.setTextColor(Color.WHITE); username.setHintTextColor(Color.GRAY);
        username.setBackgroundTintList(android.content.res.ColorStateList.valueOf(Color.rgb(65,130,190)));
        root.addView(username, new LinearLayout.LayoutParams(-1,dp(52)));
        root.addView(gap(12));

        TextView verTitle = text("GAME VERSION",12,Color.LTGRAY); root.addView(verTitle);
        LinearLayout filters = new LinearLayout(this); filters.setOrientation(LinearLayout.HORIZONTAL);
        for (String f : new String[]{"release","snapshot","old_beta","old_alpha","gist","imported"}) {
            Button b = button(f.replace("_"," ").toUpperCase(Locale.ROOT));
            b.setOnClickListener(v -> { filter=f; updateVersions(); });
            filters.addView(b,new LinearLayout.LayoutParams(0,dp(42),1));
        }
        root.addView(filters);
        versionSpinner = new Spinner(this);
        root.addView(versionSpinner,new LinearLayout.LayoutParams(-1,dp(52)));
        root.addView(gap(12));

        Button download = button("DOWNLOAD CLIENT JAR");
        download.setOnClickListener(v -> downloadSelected()); root.addView(download);
        Button importFolder = button("IMPORT CLIENT FOLDER (.JAR + .JSON)");
        importFolder.setOnClickListener(v -> chooseImportFolder()); root.addView(importFolder);
        progress = new ProgressBar(this,null,android.R.attr.progressBarStyleHorizontal);
        progress.setMax(100); progress.setVisibility(View.GONE); root.addView(progress,new LinearLayout.LayoutParams(-1,dp(8)));
        status = text("Loading official version list…",13,Color.LTGRAY); root.addView(status);
        root.addView(gap(8));
        installed = text("INSTALLED CLIENTS\nNone yet",13,Color.WHITE); root.addView(installed);
        root.addView(gap(18));

        TextView settings = text("PERFORMANCE ENHANCER",14,Color.WHITE);
        settings.setTypeface(null,Typeface.BOLD); root.addView(settings);
        deviceInfo = text("Detecting device hardware…",12,Color.LTGRAY); root.addView(deviceInfo);
        performanceSummary = text("Choose a preset or let Plt-JAVA recommend settings.",12,Color.rgb(150,205,255));
        root.addView(performanceSummary); root.addView(gap(8));

        root.addView(text("PERFORMANCE PRESET",12,Color.LTGRAY));
        presetSpinner = new Spinner(this);
        String[] presets={"Low-End Device","Balanced","High FPS","Visual Quality"};
        ArrayAdapter<String> presetAdapter=new ArrayAdapter<>(this,android.R.layout.simple_spinner_item,presets);
        presetAdapter.setDropDownViewResource(android.R.layout.simple_spinner_dropdown_item);
        presetSpinner.setAdapter(presetAdapter);
        root.addView(presetSpinner,new LinearLayout.LayoutParams(-1,dp(48)));
        presetSpinner.setOnItemSelectedListener(new android.widget.AdapterView.OnItemSelectedListener() {
            public void onNothingSelected(android.widget.AdapterView<?> p) {}
            public void onItemSelected(android.widget.AdapterView<?> p,View v,int pos,long id) {
                performancePreset=presets[pos]; applyPreset(performancePreset,true);
            }
        });
        root.addView(gap(6));

        root.addView(text("OPTIMIZATION PRIORITY",12,Color.LTGRAY));
        prioritySpinner = new Spinner(this);
        String[] priorities={"FPS Priority","Balanced","Visual Quality"};
        ArrayAdapter<String> priorityAdapter=new ArrayAdapter<>(this,android.R.layout.simple_spinner_item,priorities);
        priorityAdapter.setDropDownViewResource(android.R.layout.simple_spinner_dropdown_item);
        prioritySpinner.setAdapter(priorityAdapter);
        root.addView(prioritySpinner,new LinearLayout.LayoutParams(-1,dp(48)));
        prioritySpinner.setOnItemSelectedListener(new android.widget.AdapterView.OnItemSelectedListener() {
            public void onNothingSelected(android.widget.AdapterView<?> p) {}
            public void onItemSelected(android.widget.AdapterView<?> p,View v,int pos,long id) {
                performancePriority=priorities[pos]; applyPriority(); savePerformanceSettings();
            }
        });
        Button autoBest=button("AUTO SET BEST FOR THIS DEVICE");
        autoBest.setOnClickListener(v -> autoSetBest()); root.addView(autoBest);
        root.addView(gap(8));

        memoryLabel=text("Java memory allocation: "+memoryMb+" MB",14,Color.WHITE); root.addView(memoryLabel);
        memoryBar=new SeekBar(this); memoryBar.setMax(14);
        memoryBar.setProgress(Math.max(0,Math.min(14,(memoryMb-512)/256)));
        memoryBar.setOnSeekBarChangeListener(new SeekBar.OnSeekBarChangeListener() {
            public void onProgressChanged(SeekBar bar,int p,boolean user) {
                memoryMb=512+p*256; memoryLabel.setText("Java memory allocation: "+memoryMb+" MB");
            }
            public void onStartTrackingTouch(SeekBar bar) {}
            public void onStopTrackingTouch(SeekBar bar) { savePerformanceSettings(); }
        });
        root.addView(memoryBar);
        root.addView(text("Render distance: 2–16 chunks",12,Color.LTGRAY));
        renderDistanceBar=new SeekBar(this); renderDistanceBar.setMax(14);
        renderDistanceBar.setProgress(6);
        renderDistanceBar.setOnSeekBarChangeListener(new SeekBar.OnSeekBarChangeListener() {
            public void onProgressChanged(SeekBar bar,int p,boolean user) { renderDistance=2+p; }
            public void onStartTrackingTouch(SeekBar bar) {}
            public void onStopTrackingTouch(SeekBar bar) { savePerformanceSettings(); }
        });
        root.addView(renderDistanceBar);
        root.addView(text("Particle density: Minimal / Decreased / All",12,Color.LTGRAY));
        particleBar=new SeekBar(this); particleBar.setMax(2); particleBar.setProgress(0);
        particleBar.setOnSeekBarChangeListener(new SeekBar.OnSeekBarChangeListener() {
            public void onProgressChanged(SeekBar bar,int p,boolean user) { particleLevel=p; }
            public void onStartTrackingTouch(SeekBar bar) {}
            public void onStopTrackingTouch(SeekBar bar) { savePerformanceSettings(); }
        });
        root.addView(particleBar);
        fastBox=check("Fast graphics",fastGraphics); fastBox.setOnCheckedChangeListener((v,c)->{fastGraphics=c;savePerformanceSettings();}); root.addView(fastBox);
        cloudBox=check("Clouds",clouds); cloudBox.setOnCheckedChangeListener((v,c)->{clouds=c;savePerformanceSettings();}); root.addView(cloudBox);
        smoothBox=check("Smooth lighting",smoothLighting); smoothBox.setOnCheckedChangeListener((v,c)->{smoothLighting=c;savePerformanceSettings();}); root.addView(smoothBox);
        animationBox=check("Reduce launcher animations / background work",reducedAnimations);
        animationBox.setOnCheckedChangeListener((v,c)->{reducedAnimations=c;savePerformanceSettings();}); root.addView(animationBox);
        Button resetPerf=button("RESET PERFORMANCE SETTINGS");
        resetPerf.setOnClickListener(v -> { performancePreset="Balanced"; applyPreset("Balanced",false); savePerformanceSettings(); });
        root.addView(resetPerf);
        root.addView(gap(12));

        TextView controlsTitle=text("TOUCH CONTROLS",12,Color.LTGRAY); root.addView(controlsTitle);
        TextView controls=text("Recommended in-game layout\nLEFT: movement joystick • RIGHT: camera drag\nACTION: jump • attack • use • sneak • inventory\nConfigure button positions and sensitivity inside your compatible game runtime.",13,Color.WHITE);
        root.addView(controls);
        Button controlsBtn=button("CONTROL SETUP GUIDE"); controlsBtn.setOnClickListener(v -> new AlertDialog.Builder(this)
            .setTitle("Touch controls").setMessage("Plt-JAVA is the version/profile manager. Touchscreen controls are rendered by the Android Java runtime while the game is running. In that runtime, enable the on-screen gamepad and arrange the movement stick on the lower left, camera area on the right, and jump/action buttons on the lower right.").setPositiveButton("OK",null).show());
        root.addView(controlsBtn);
        root.addView(gap(16));

        Button launch=button("OPEN COMPATIBLE JAVA RUNTIME");
        launch.setOnClickListener(v -> openRuntime()); root.addView(launch);
        TextView warning=text("A compatible Android Java + LWJGL runtime is required to actually play. Plt-JAVA downloads official client artifacts but does not bundle a JVM or graphics drivers.",12,Color.rgb(255,190,110));
        root.addView(warning); root.addView(gap(14));

        TextView logTitle=text("DEBUG TERMINAL",12,Color.LTGRAY); root.addView(logTitle);
        log=text("Plt-JAVA initialized.\n",11,Color.WHITE); log.setTextColor(Color.rgb(120,220,160)); log.setTextSize(11);
        log.setTypeface(Typeface.MONOSPACE); log.setBackgroundColor(Color.rgb(5,8,13)); log.setPadding(dp(10),dp(10),dp(10),dp(10)); root.addView(log);
        Button refresh=button("REFRESH VERSION LIST"); refresh.setOnClickListener(v -> fetchVersions()); root.addView(refresh);
    }
    private View gap(int h) { View v=new View(this); v.setLayoutParams(new LinearLayout.LayoutParams(1,dp(h))); return v; }
    private Button button(String label) {
        Button b=new Button(this); b.setText(label); b.setTextSize(11); b.setTextColor(Color.WHITE);
        b.setAllCaps(false); b.setBackgroundTintList(android.content.res.ColorStateList.valueOf(Color.rgb(30,105,175))); return b;
    }
    private void loadSaved() {
        android.content.SharedPreferences p=getPreferences(0);
        username.setText(p.getString("username","Player"));
        detectDevice();
        performancePreset=p.getString("performance_preset","Balanced");
        performancePriority=p.getString("performance_priority","Balanced");
        memoryMb=p.getInt("memory",Math.min(2048,maxMemoryMb));
        renderDistance=p.getInt("render_distance",8);
        particleLevel=p.getInt("particle_level",1);
        fastGraphics=p.getBoolean("fast_graphics",true);
        clouds=p.getBoolean("clouds",false);
        smoothLighting=p.getBoolean("smooth_lighting",false);
        reducedAnimations=p.getBoolean("reduced_animations",true);
        if(memoryLabel!=null) memoryLabel.setText("Java memory allocation: "+memoryMb+" MB");
        if(memoryBar!=null) memoryBar.setProgress(Math.max(0,Math.min(14,(memoryMb-512)/256)));
        if(renderDistanceBar!=null) renderDistanceBar.setProgress(Math.max(0,Math.min(14,renderDistance-2)));
        if(particleBar!=null) particleBar.setProgress(particleLevel);
        if(fastBox!=null) fastBox.setChecked(fastGraphics);
        if(cloudBox!=null) cloudBox.setChecked(clouds);
        if(smoothBox!=null) smoothBox.setChecked(smoothLighting);
        if(animationBox!=null) animationBox.setChecked(reducedAnimations);
        if(presetSpinner!=null) presetSpinner.setSelection(Math.max(0,Arrays.asList("Low-End Device","Balanced","High FPS","Visual Quality").indexOf(performancePreset)));
        if(prioritySpinner!=null) prioritySpinner.setSelection(Math.max(0,Arrays.asList("FPS Priority","Balanced","Visual Quality").indexOf(performancePriority)));
        if(deviceInfo!=null) deviceInfo.setText(deviceDescription());
        if(performanceSummary!=null) performanceSummary.setText("Saved preset: "+performancePreset+" • "+performancePriority);
    }
    @Override protected void onPause() {
        super.onPause();
        if(username!=null) getPreferences(0).edit().putString("username",username.getText().toString().trim()).putInt("memory",memoryMb).apply();
        savePerformanceSettings();
    }
    private CheckBox check(String label,boolean checked) {
        CheckBox box=new CheckBox(this); box.setText(label); box.setTextColor(Color.WHITE); box.setButtonTintList(android.content.res.ColorStateList.valueOf(Color.rgb(150,190,225))); box.setChecked(checked); return box;
    }
    private void detectDevice() {
        try {
            android.app.ActivityManager am=(android.app.ActivityManager)getSystemService(ACTIVITY_SERVICE);
            android.app.ActivityManager.MemoryInfo info=new android.app.ActivityManager.MemoryInfo();
            if(am!=null) am.getMemoryInfo(info);
            totalRamMb=(int)Math.max(512,info.totalMem/(1024L*1024L));
        } catch(Exception ignored) { totalRamMb=2048; }
        cpuCores=Math.max(1,Runtime.getRuntime().availableProcessors());
        int reserve=Math.max(384,(int)(totalRamMb*0.35f));
        maxMemoryMb=Math.max(512,Math.min(4096,totalRamMb-reserve));
        maxMemoryMb=(maxMemoryMb/256)*256;
        if(deviceInfo!=null) deviceInfo.setText(deviceDescription());
    }
    private String deviceDescription() {
        return "Detected device: "+(totalRamMb/1024f)+" GB RAM • "+cpuCores+" CPU cores • safe Java heap up to "+maxMemoryMb+" MB";
    }
    private void autoSetBest() {
        detectDevice();
        String best=(totalRamMb<3000 || cpuCores<=4)?"Low-End Device":(totalRamMb>=6000 && cpuCores>=8)?"High FPS":"Balanced";
        performancePreset=best;
        applyPreset(best,false);
        savePerformanceSettings();
        if(performanceSummary!=null) performanceSummary.setText("Auto selected "+best+" for detected hardware.");
        Toast.makeText(this,"Best preset applied: "+best,Toast.LENGTH_SHORT).show();
    }
    private void applyPreset(String preset,boolean save) {
        int desiredMemory;
        if("Low-End Device".equals(preset)) {
            desiredMemory=Math.min(maxMemoryMb,Math.max(512,Math.min(1024,totalRamMb/3)));
            renderDistance=4; particleLevel=0; fastGraphics=true; clouds=false; smoothLighting=false; reducedAnimations=true;
        } else if("High FPS".equals(preset)) {
            desiredMemory=Math.min(maxMemoryMb,Math.max(1024,Math.min(3072,totalRamMb/2)));
            renderDistance=8; particleLevel=0; fastGraphics=true; clouds=false; smoothLighting=false; reducedAnimations=true;
        } else if("Visual Quality".equals(preset)) {
            desiredMemory=Math.min(maxMemoryMb,Math.max(1024,Math.min(4096,totalRamMb/2)));
            renderDistance=12; particleLevel=2; fastGraphics=false; clouds=true; smoothLighting=true; reducedAnimations=false;
        } else {
            desiredMemory=Math.min(maxMemoryMb,Math.max(768,Math.min(2048,totalRamMb*2/5)));
            renderDistance=8; particleLevel=1; fastGraphics=true; clouds=false; smoothLighting=true; reducedAnimations=true;
        }
        memoryMb=Math.max(512,desiredMemory);
        if(memoryLabel!=null) memoryLabel.setText("Java memory allocation: "+memoryMb+" MB");
        if(memoryBar!=null) memoryBar.setProgress(Math.max(0,Math.min(14,(memoryMb-512)/256)));
        if(renderDistanceBar!=null) renderDistanceBar.setProgress(Math.max(0,Math.min(14,renderDistance-2)));
        if(particleBar!=null) particleBar.setProgress(particleLevel);
        if(fastBox!=null) fastBox.setChecked(fastGraphics);
        if(cloudBox!=null) cloudBox.setChecked(clouds);
        if(smoothBox!=null) smoothBox.setChecked(smoothLighting);
        if(animationBox!=null) animationBox.setChecked(reducedAnimations);
        if(performanceSummary!=null) performanceSummary.setText(preset+" preset • "+renderDistance+" chunk render distance target");
        if(save) savePerformanceSettings();
    }
    private void applyPriority() {
        if("FPS Priority".equals(performancePriority)) {
            renderDistance=Math.min(renderDistance,6); particleLevel=0; fastGraphics=true; clouds=false; smoothLighting=false;
        } else if("Visual Quality".equals(performancePriority)) {
            renderDistance=Math.max(renderDistance,10); particleLevel=2; fastGraphics=false; clouds=true; smoothLighting=true;
        }
        if(renderDistanceBar!=null) renderDistanceBar.setProgress(Math.max(0,Math.min(14,renderDistance-2)));
        if(particleBar!=null) particleBar.setProgress(particleLevel);
        if(fastBox!=null) fastBox.setChecked(fastGraphics);
        if(cloudBox!=null) cloudBox.setChecked(clouds);
        if(smoothBox!=null) smoothBox.setChecked(smoothLighting);
    }
    private void savePerformanceSettings() {
        if(getPreferences(0)==null) return;
        getPreferences(0).edit().putInt("memory",memoryMb).putString("performance_preset",performancePreset)
            .putString("performance_priority",performancePriority).putInt("render_distance",renderDistance)
            .putInt("particle_level",particleLevel).putBoolean("fast_graphics",fastGraphics)
            .putBoolean("clouds",clouds).putBoolean("smooth_lighting",smoothLighting)
            .putBoolean("reduced_animations",reducedAnimations).apply();
    }
    private void say(String s) {
        runOnUiThread(() -> { status.setText(s); if(log!=null) log.append("\n"+s); });
    }
    private String get(String url) throws Exception {
        HttpURLConnection c=(HttpURLConnection)new URL(url).openConnection();
        c.setConnectTimeout(15000); c.setReadTimeout(20000); c.setRequestProperty("User-Agent","Plt-JAVA/1.0");
        try(InputStream in=c.getInputStream(); ByteArrayOutputStream out=new ByteArrayOutputStream()) {
            byte[] b=new byte[8192]; int n; while((n=in.read(b))!=-1) out.write(b,0,n);
            return out.toString("UTF-8");
        } finally { c.disconnect(); }
    }
    private void fetchVersions() {
        say("Fetching official Mojang version manifest…");
        io.execute(() -> {
            try {
                JSONObject manifest=new JSONObject(get(MANIFEST)); JSONArray list=manifest.getJSONArray("versions");
                versions.clear(); for(int i=0;i<list.length();i++) versions.add(list.getJSONObject(i));
                addImportedVersions();
                int added=0;
                String md=get(GIST);
                for(String line:md.split("\\r?\\n")) {
                    String[] cells=line.split("\\|");
                    if(cells.length>=4 && !cells[1].trim().equalsIgnoreCase("Minecraft Version") && cells[1].trim().matches("[0-9a-zA-Z._-]+")) {
                        String id=cells[1].trim(), clientUrl=cells[3].trim();
                        if(clientUrl.startsWith("https://") && findVersion(id)==null) {
                            JSONObject extra=new JSONObject(); extra.put("id",id); extra.put("type","gist");
                            extra.put("url",clientUrl); extra.put("direct",true); versions.add(extra); added++;
                        }
                    }
                }
                final int gistAdded=added;
                runOnUiThread(this::updateVersions); say("Loaded "+list.length()+" official versions and "+gistAdded+" additional Gist entries.");
            } catch(Exception e) { say("Version list error: "+e.getMessage()); }
        });
    }
    private JSONObject findVersion(String id) { for(JSONObject v:versions) if(id.equals(v.optString("id"))) return v; return null; }

    private void addImportedVersions() {
        File root=new File(getExternalFilesDir(null),"versions");
        File[] dirs=root.listFiles();
        if(dirs==null) return;
        for(File dir:dirs) {
            if(new File(dir,"client.jar").isFile() && new File(dir,"version.json").isFile()) {
                try {
                    JSONObject item=new JSONObject(); item.put("id",dir.getName());
                    item.put("type","imported"); item.put("imported",true);
                    if(findVersion(dir.getName())==null) versions.add(item);
                } catch(Exception ignored) {}
            }
        }
    }

    private void chooseImportFolder() {
        Intent intent=new Intent(Intent.ACTION_OPEN_DOCUMENT_TREE);
        intent.addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION | Intent.FLAG_GRANT_PERSISTABLE_URI_PERMISSION);
        startActivityForResult(intent,REQUEST_IMPORT_FOLDER);
    }

    @Override protected void onActivityResult(int requestCode,int resultCode,Intent data) {
        super.onActivityResult(requestCode,resultCode,data);
        if(requestCode!=REQUEST_IMPORT_FOLDER || resultCode!=RESULT_OK || data==null || data.getData()==null) return;
        Uri tree=data.getData();
        try { getContentResolver().takePersistableUriPermission(tree,Intent.FLAG_GRANT_READ_URI_PERMISSION); }
        catch(Exception ignored) {}
        progress.setVisibility(View.VISIBLE); progress.setProgress(0);
        say("Importing selected client folder…");
        io.execute(() -> importClientFolder(tree));
    }

    private void importClientFolder(Uri tree) {
        try {
            String documentId=DocumentsContract.getTreeDocumentId(tree);
            Uri children=DocumentsContract.buildChildDocumentsUriUsingTree(tree,documentId);
            String jarId=null,jsonId=null,jarName=null,jsonName=null;
            try(Cursor cursor=getContentResolver().query(children,
                    new String[]{DocumentsContract.Document.COLUMN_DOCUMENT_ID,DocumentsContract.Document.COLUMN_DISPLAY_NAME},
                    null,null,null)) {
                if(cursor==null) throw new IOException("Could not read the selected folder.");
                while(cursor.moveToNext()) {
                    String name=cursor.getString(1);
                    if(name==null) continue;
                    String lower=name.toLowerCase(Locale.ROOT);
                    if(lower.endsWith(".jar") && jarId==null) { jarId=cursor.getString(0); jarName=name; }
                    if(lower.endsWith(".json") && jsonId==null) { jsonId=cursor.getString(0); jsonName=name; }
                }
            }
            if(jarId==null || jsonId==null)
                throw new IOException("The selected folder must contain both a .jar client file and a .json version file.");
            Uri jarUri=DocumentsContract.buildDocumentUriUsingTree(tree,jarId);
            Uri jsonUri=DocumentsContract.buildDocumentUriUsingTree(tree,jsonId);
            JSONObject metadata;
            try(InputStream in=getContentResolver().openInputStream(jsonUri)) {
                if(in==null) throw new IOException("Could not open the version JSON.");
                ByteArrayOutputStream out=new ByteArrayOutputStream(); byte[] buf=new byte[8192]; int n;
                while((n=in.read(buf))!=-1) out.write(buf,0,n);
                metadata=new JSONObject(out.toString("UTF-8"));
            }
            String id=metadata.optString("id","");
            if(id.isEmpty()) id=metadata.optString("inheritsFrom","");
            if(id.isEmpty()) id=jarName.replaceAll("(?i)\\.jar$","");
            id=id.replaceAll("[^A-Za-z0-9._-]","_");
            if(id.isEmpty()) id="imported-client";
            File dir=new File(getExternalFilesDir(null),"versions/"+id);
            if(!dir.exists()&&!dir.mkdirs()) throw new IOException("Could not create the imported version directory.");
            copyUriToFile(jarUri,new File(dir,"client.jar"));
            copyUriToFile(jsonUri,new File(dir,"version.json"));
            final String importedId=id;
            final String importedJarName=jarName;
            final String importedJsonName=jsonName;
            runOnUiThread(() -> {
                progress.setProgress(100); progress.setVisibility(View.GONE);
                addImportedVersions(); filter="imported"; updateVersions(); refreshInstalled();
                say("Imported "+importedId+" successfully ("+importedJarName+" + "+importedJsonName+").");
                new AlertDialog.Builder(this).setTitle("Client imported")
                    .setMessage(importedId+" was added to the IMPORTED version list. Both files are saved in Plt-JAVA's private version storage.")
                    .setPositiveButton("OK",null).show();
            });
        } catch(Exception e) {
            runOnUiThread(() -> {
                progress.setVisibility(View.GONE);
                say("Import failed: "+e.getMessage());
                new AlertDialog.Builder(this).setTitle("Import failed")
                    .setMessage(e.getMessage()==null?"Unknown import error":e.getMessage())
                    .setPositiveButton("OK",null).show();
            });
        }
    }

    private void copyUriToFile(Uri source,File target) throws Exception {
        File temp=new File(target.getParentFile(),target.getName()+".part");
        try(InputStream in=getContentResolver().openInputStream(source);
            FileOutputStream out=new FileOutputStream(temp)) {
            if(in==null) throw new IOException("Could not open selected file.");
            byte[] buf=new byte[32768]; int n;
            while((n=in.read(buf))!=-1) out.write(buf,0,n);
        }
        if(target.exists()&&!target.delete()) throw new IOException("Could not replace "+target.getName());
        if(!temp.renameTo(target)) throw new IOException("Could not save "+target.getName());
    }
    private void updateVersions() {
        ArrayList<String> labels=new ArrayList<>();
        for(JSONObject v:versions) if(filter.equals(v.optString("type"))) labels.add(v.optString("id"));
        if(labels.isEmpty()) labels.add("No versions in this channel");
        ArrayAdapter<String> a=new ArrayAdapter<>(this,android.R.layout.simple_spinner_item,labels);
        a.setDropDownViewResource(android.R.layout.simple_spinner_dropdown_item); versionSpinner.setAdapter(a);
    }
    private JSONObject selected() {
        if(versionSpinner.getSelectedItem()==null) return null;
        String id=versionSpinner.getSelectedItem().toString();
        for(JSONObject v:versions) if(id.equals(v.optString("id"))) return v;
        return null;
    }
    private void downloadSelected() {
        JSONObject v=selected(); if(v==null) { say("Select a valid version first."); return; }
        String id=v.optString("id");
        progress.setVisibility(View.VISIBLE); progress.setProgress(0);
        say("Resolving "+id+" client metadata…");
        io.execute(() -> {
            try {
                String url, sha="";
                if(v.optBoolean("direct")) {
                    url=v.getString("url");
                    say("Using Gist client JAR link for "+id+"…");
                } else {
                    JSONObject meta=new JSONObject(get(v.getString("url")));
                    JSONObject downloads=meta.getJSONObject("downloads");
                    if(!downloads.has("client")) throw new Exception("This version has no client JAR in official metadata.");
                    JSONObject client=downloads.getJSONObject("client");
                    url=client.getString("url"); sha=client.optString("sha1","");
                }
                File dir=new File(getExternalFilesDir(null),"versions/"+id); if(!dir.exists()&&!dir.mkdirs()) throw new IOException("Cannot create version directory");
                File target=new File(dir,"client.jar"), temp=new File(dir,"client.jar.part");
                HttpURLConnection c=(HttpURLConnection)new URL(url).openConnection(); c.setConnectTimeout(20000); c.setReadTimeout(60000);
                long total=c.getContentLengthLong(), done=0;
                try(InputStream in=c.getInputStream(); FileOutputStream out=new FileOutputStream(temp)) {
                    byte[] buf=new byte[32768]; int n;
                    while((n=in.read(buf))!=-1) {
                        out.write(buf,0,n); done+=n; final int pct=total>0?(int)(done*100/total):0;
                        runOnUiThread(() -> progress.setProgress(pct));
                    }
                } finally { c.disconnect(); }
                if(!sha.isEmpty()&&!sha.equalsIgnoreCase(sha1(temp))) { temp.delete(); throw new Exception("SHA-1 verification failed; file removed."); }
                if(target.exists()) target.delete();
                if(!temp.renameTo(target)) throw new IOException("Unable to finalize downloaded JAR");
                say("Installed "+id+" client.jar ("+(done/1024)+" KB)"+(sha.isEmpty()?", Gist source (no hash supplied)":", SHA-1 verified")+".");
                runOnUiThread(() -> { progress.setProgress(100); refreshInstalled(); });
            } catch(Exception e) { say("Download failed: "+e.getMessage()); runOnUiThread(() -> progress.setVisibility(View.GONE)); }
        });
    }
    private String sha1(File file) throws Exception {
        MessageDigest md=MessageDigest.getInstance("SHA-1");
        try(InputStream in=new FileInputStream(file)) { byte[] b=new byte[32768]; int n; while((n=in.read(b))!=-1) md.update(b,0,n); }
        StringBuilder s=new StringBuilder(); for(byte x:md.digest()) s.append(String.format(Locale.ROOT,"%02x",x)); return s.toString();
    }
    private void refreshInstalled() {
        File dir=new File(getExternalFilesDir(null),"versions"); StringBuilder b=new StringBuilder("INSTALLED CLIENTS\n");
        File[] dirs=dir.listFiles(); int count=0;
        if(dirs!=null) for(File d:dirs) { File jar=new File(d,"client.jar"); if(jar.isFile()) { b.append("• ").append(d.getName()); if(new File(d,"version.json").isFile()) b.append("  [JAR + JSON]"); b.append("\n"); count++; } }
        if(count==0) b.append("None yet"); installed.setText(b.toString());
    }
    private void openRuntime() {
        String[] packages={"com.movtery.zalithlauncher","net.kdt.pojavlaunch"};
        for(String p:packages) {
            android.content.Intent i=getPackageManager().getLaunchIntentForPackage(p);
            if(i!=null) { startActivity(i); say("Opened installed runtime: "+p); return; }
        }
        new AlertDialog.Builder(this).setTitle("Compatible runtime required")
            .setMessage("Install a current Android Minecraft Java runtime (for example Amethyst or PojavLauncher) separately. Then import the downloaded client version using that runtime's supported version/instance manager. Runtime launch APIs vary, so Plt-JAVA will not silently pass unsupported launch parameters.")
            .setPositiveButton("OK",null).show();
        say("No recognized Java runtime installed. Downloaded JARs remain in app storage.");
    }
    @Override protected void onDestroy() { super.onDestroy(); io.shutdown(); }
}
