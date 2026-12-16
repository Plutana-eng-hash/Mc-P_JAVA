from pathlib import Path

root = Path("runtime-source/app_pojavlauncher/src/main/java/net/kdt/pojavlaunch")
gamepad_file = root / "customcontrols/gamepad/Gamepad.java"
gamepad = gamepad_file.read_text()

# The runtime already routes the right stick to mouse motion while Minecraft is
# grabbed. Keep the matching cursor overlay visible and in sync with that motion.
old = """            if(!isGrabbing){
                CallbackBridge.mouseX = MathUtils.clamp(CallbackBridge.mouseX, 0, CallbackBridge.windowWidth);
                CallbackBridge.mouseY = MathUtils.clamp(CallbackBridge.mouseY, 0, CallbackBridge.windowHeight);
                placePointerView((int) (CallbackBridge.mouseX / PREF_SCALE_FACTOR), (int) (CallbackBridge.mouseY/ PREF_SCALE_FACTOR));
            }

            //Send the mouse to the game"""
new = """            CallbackBridge.mouseX = MathUtils.clamp(CallbackBridge.mouseX, 0, CallbackBridge.windowWidth);
            CallbackBridge.mouseY = MathUtils.clamp(CallbackBridge.mouseY, 0, CallbackBridge.windowHeight);
            if (mPointerImageView.getParent() != null) {
                placePointerView((int) (CallbackBridge.mouseX / PREF_SCALE_FACTOR),
                        (int) (CallbackBridge.mouseY / PREF_SCALE_FACTOR));
            }

            //Send the mouse to the game"""
if old in gamepad:
    gamepad = gamepad.replace(old, new, 1)
elif "placePointerView((int) (CallbackBridge.mouseX / PREF_SCALE_FACTOR)" not in gamepad:
    raise SystemExit("Could not locate Gamepad mouse cursor update block")

old = """            mCurrentMap = mGameMap;
            mPointerImageView.setVisibility(View.INVISIBLE);
            mMouseSensitivity = 18;"""
new = """            mCurrentMap = mGameMap;
            boolean showInGameCursor = net.kdt.pojavlaunch.prefs.LauncherPreferences.DEFAULT_PREF
                    .getBoolean("controller_cursor_ingame", true);
            mPointerImageView.setVisibility(showInGameCursor ? View.VISIBLE : View.INVISIBLE);
            mMouseSensitivity = 18;"""
if old in gamepad:
    gamepad = gamepad.replace(old, new, 1)
elif 'getBoolean("controller_cursor_ingame", true)' not in gamepad:
    raise SystemExit("Could not locate Gamepad grabbed-state cursor visibility")

gamepad_file.write_text(gamepad)

# Add a setting for users who prefer a clean in-game screen.
res_root = root.parents[3] / "res"
prefs_file = res_root / "xml/pref_control.xml"
prefs = prefs_file.read_text()
if 'android:key="controller_cursor_ingame"' not in prefs:
    anchor = 'android:key="stick_deadzone"'
    pos = prefs.find(anchor)
    if pos < 0:
        raise SystemExit("Could not locate the controller stick dead-zone preference")
    end = prefs.find("/>", pos)
    if end < 0:
        raise SystemExit("Could not locate the end of the stick dead-zone preference")
    end += 2
    option = """

                <androidx.preference.SwitchPreferenceCompat
                    android:key="controller_cursor_ingame"
                    android:defaultValue="true"
                    android:title="Show joystick mouse cursor in-game"
                    android:summary="Keep a visible pointer on screen while the right stick moves the in-game mouse. Turn off to hide it." />"""
    prefs = prefs[:end] + option + prefs[end:]
    prefs_file.write_text(prefs)

# Give the controller mapper a clear, high-contrast focus outline. The outline
# follows focus on the row, expansion target, or any key-mapping control, while
# retaining the green live-input indication.
adapter_file = root / "customcontrols/gamepad/GamepadMapperAdapter.java"
adapter = adapter_file.read_text()
if "mPltHasFocus" not in adapter:
    adapter = adapter.replace(
        "import android.graphics.Color;",
        "import android.graphics.Color;\nimport android.graphics.drawable.GradientDrawable;",
        1
    )
    adapter = adapter.replace(
        "        private short[] mKeycodes;",
        "        private short[] mKeycodes;\n        private boolean mPltHasFocus;\n        private boolean mPltPressed;",
        1
    )
    adapter = adapter.replace(
        """            View defaultView = itemView.findViewById(R.id.controller_mapper_default_view);
            defaultView.setOnClickListener(this);""",
        """            itemView.setFocusable(true);
            itemView.setFocusableInTouchMode(true);
            itemView.setOnFocusChangeListener((v, focused) -> setPltFocus(focused));
            View defaultView = itemView.findViewById(R.id.controller_mapper_default_view);
            defaultView.setFocusable(true);
            defaultView.setOnFocusChangeListener((v, focused) -> setPltFocus(focused));
            defaultView.setOnClickListener(this);""",
        1
    )
    adapter = adapter.replace(
        """            for(Spinner spinner : mKeySpinners) {
                spinner.setAdapter(mKeyAdapter);
                spinner.setOnItemSelectedListener(this);
            }""",
        """            for(Spinner spinner : mKeySpinners) {
                spinner.setAdapter(mKeyAdapter);
                spinner.setFocusable(true);
                spinner.setFocusableInTouchMode(true);
                spinner.setOnFocusChangeListener((v, focused) -> setPltFocus(focused));
                spinner.setOnItemSelectedListener(this);
            }
            mToggleableSwitch.setOnFocusChangeListener((v, focused) -> setPltFocus(focused));
            refreshPltHighlight();""",
        1
    )
    adapter = adapter.replace(
        """        private void setPressed(boolean pressed) {
            itemView.setBackgroundColor(pressed ? COLOR_ACTIVE_BUTTON : Color.TRANSPARENT);
        }""",
        """        private int pltDp(float value) {
            return Math.round(value * mContext.getResources().getDisplayMetrics().density);
        }

        private void setPltFocus(boolean focused) {
            mPltHasFocus = focused;
            refreshPltHighlight();
        }

        private void refreshPltHighlight() {
            GradientDrawable background = new GradientDrawable();
            background.setColor(mPltPressed ? COLOR_ACTIVE_BUTTON :
                    (mPltHasFocus ? 0x4433B5E5 : 0x11000000));
            background.setCornerRadius(pltDp(9));
            background.setStroke(pltDp(mPltHasFocus ? 3 : 1),
                    mPltHasFocus ? 0xFFFFD54F : 0x667A8799);
            itemView.setBackground(background);
            itemView.setElevation(mPltHasFocus ? pltDp(3) : 0);
        }

        private void setPressed(boolean pressed) {
            mPltPressed = pressed;
            refreshPltHighlight();
        }""",
        1
    )
    if "private void refreshPltHighlight()" not in adapter:
        raise SystemExit("Could not install controller mapper focus highlighting")
    adapter_file.write_text(adapter)

# Focus the first mapping row immediately instead of leaving focus on the
# RecyclerView container, so a controller always has a visible starting target.
fragment_file = root / "fragments/GamepadMapperFragment.java"
fragment = fragment_file.read_text()
old = "        buttonRecyclerView.requestFocus();"
new = """        buttonRecyclerView.addOnChildAttachStateChangeListener(new RecyclerView.OnChildAttachStateChangeListener() {
            @Override public void onChildViewAttachedToWindow(View child) {
                if (buttonRecyclerView.getChildAdapterPosition(child) != 0) return;
                View target = child.findViewById(R.id.controller_mapper_default_view);
                if (target != null) target.requestFocus();
                else child.requestFocus();
                buttonRecyclerView.removeOnChildAttachStateChangeListener(this);
            }
            @Override public void onChildViewDetachedFromWindow(View child) { }
        });"""
if old in fragment:
    fragment = fragment.replace(old, new, 1)
elif "addOnChildAttachStateChangeListener" not in fragment:
    raise SystemExit("Could not set initial controller mapper focus")
fragment_file.write_text(fragment)

print("Controller cursor visibility and high-contrast mapper focus patches applied.")
