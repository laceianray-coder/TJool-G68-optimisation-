import re

# 1. switch-meta/dxvk-sarek.conf
open("switch-meta/dxvk-sarek.conf", "w").write(
    "# DXVK configuration tuned for Samsung Galaxy A54 5G (Exynos 1380 / Mali-G68 MP5)\n"
    "dxvk.numCompilerThreads = 4\ndxvk.numShaderCompilerThreads = 4\nd3d9.maxFrameLatency = 1\n"
    "dxvk.shaderCompilationMethod = async\ndxvk.asyncPipeCompiler = True\ndxvk.useRawSsbo = True\n"
    "d3d9.presentInterval = 0\nd3d9.deviceLocalConstantBuffers = False\n"
    "d3d9.floatEmulation = False\nd3d9.strictPow = False\n"
    "d3d9.deferSurfaceCreation = True\ndxvk.trackPipelineLifetime = True\nd3d9.samplerAnisotropy = 4\n"
)
print("[1/8] dxvk-sarek.conf")

# 2. cmake/t5jool.cmake
cm = open("cmake/t5jool.cmake").read()
if "-mtune=cortex-a78" not in cm:
    cm = cm.replace("-march=armv8.2-a+fp16+dotprod+rcpc)", "-march=armv8.2-a+fp16+dotprod+rcpc -mtune=cortex-a78 -O3)")
open("cmake/t5jool.cmake", "w").write(cm)
print("[2/8] t5jool.cmake")

# 3. src/platform/android/bo1_android.cpp
ba = open("src/platform/android/bo1_android.cpp").read()
if "#include <sched.h>" not in ba:
    ba = ba.replace("#include <pthread.h>", "#include <pthread.h>\n#include <sched.h>", 1)
if "sched_setaffinity" not in ba:
    t = 'setenv("T5JOOL_HOME", g_home.c_str(), 1);'
    ba = ba.replace(t,
        'cpu_set_t cpuset; CPU_ZERO(&cpuset);\n'
        '    for (int c = 4; c < 8; ++c) CPU_SET(c, &cpuset);\n'
        '    if (sched_setaffinity(0, sizeof(cpu_set_t), &cpuset) == 0)\n'
        '        LogI("Exynos 1380: bound engine thread to Cortex-A78 cores (4-7)");\n    ' + t, 1)
open("src/platform/android/bo1_android.cpp", "w").write(ba)
print("[3/8] bo1_android.cpp")

# 4. src/t5/t5_touch.cpp
tt = open("src/t5/t5_touch.cpp").read()
if "bo1_touch_prone" not in tt:
    tt = tt.replace("*bo1_touch_button_look, *bo1_touch_adsfire, *bo1_touch_sticks;",
                    "*bo1_touch_button_look, *bo1_touch_adsfire, *bo1_touch_sticks, *bo1_touch_prone, *bo1_touch_deadzone, *bo1_touch_stick_sens;")
    tt = tt.replace("    ICON_R3,\n    ICON_COUNT", "    ICON_R3,\n    ICON_PRONE,\n    ICON_COUNT")
    tt = tt.replace("{ ICON_R3, XINPUT_GAMEPAD_RIGHT_THUMB, 0, 500, 230, 30, false, false },\n};",
                    "{ ICON_R3, XINPUT_GAMEPAD_RIGHT_THUMB, 0, 500, 230, 30, false, false },\n    { ICON_PRONE, XINPUT_GAMEPAD_B, 4, 150, 420, 34, false, false },\n};")
    tt = tt.replace(
        "bool ButtonShown(int i)\n{\n    if (s_buttons[i].icon == ICON_L3 || s_buttons[i].icon == ICON_R3)\n        return bo1_touch_sticks && bo1_touch_sticks->current.enabled;\n    return s_buttons[i].icon != ICON_ADSFIRE || (bo1_touch_adsfire && bo1_touch_adsfire->current.enabled);\n}",
        "bool ButtonShown(int i)\n{\n    if (s_buttons[i].icon == ICON_L3 || s_buttons[i].icon == ICON_R3)\n        return bo1_touch_sticks && bo1_touch_sticks->current.enabled;\n    if (s_buttons[i].icon == ICON_PRONE)\n        return bo1_touch_prone && bo1_touch_prone->current.enabled;\n    return s_buttons[i].icon != ICON_ADSFIRE || (bo1_touch_adsfire && bo1_touch_adsfire->current.enabled);\n}")
    tt = tt.replace("    case ICON_L3:\n    case ICON_R3: // a stick seen from above; the label goes over it",
                    "    case ICON_L3:\n    case ICON_R3:\n    case ICON_PRONE:")
    tt = tt.replace('"t5jool_touch_l3", "t5jool_touch_r3" };', '"t5jool_touch_l3", "t5jool_touch_r3", "t5jool_touch_prone" };')
    tt = tt.replace(
        'enum ToolButton { TOOL_SMALLER, TOOL_BIGGER, TOOL_RESET, TOOL_DONE, TOOL_COUNT };\nconst char *const s_toolLabels[TOOL_COUNT] = { "-", "+", "Reset", "Done" };\n\nvoid ToolRect(int t, float *x, float *y, float *w, float *h)\n{\n    const float u = s_H / 720.0f;\n    const float widths[TOOL_COUNT] = { 70.0f, 70.0f, 130.0f, 130.0f };',
        'int s_inGameProfile = 0;\nenum ToolButton { TOOL_SMALLER, TOOL_BIGGER, TOOL_PROFILE, TOOL_CODM, TOOL_RESET, TOOL_DONE, TOOL_COUNT };\nconst char *const s_toolLabels[TOOL_COUNT] = { "-", "+", "Profile", "+CODM", "Reset", "Done" };\nvoid ApplyInGameProfile(int p) {\n    ResetLayout();\n    auto setP = [](int idx, float nx, float ny, float sc) { if (idx >= 0 && idx <= BUTTON_COUNT) s_place[idx] = { true, nx, ny, sc }; };\n    if (p == 1) { setP(0,0.88f,0.72f,1.25f); setP(1,0.76f,0.76f,1.15f); if (BUTTON_COUNT>16) setP(16,0.84f,0.48f,1.10f); }\n    else if (p == 2) { setP(3,0.90f,0.22f,1.20f); setP(0,0.90f,0.65f,1.30f); setP(1,0.78f,0.68f,1.10f); setP(11,0.12f,0.25f,1.35f); }\n    else if (p == 3) { setP(11,0.12f,0.22f,1.40f); setP(1,0.88f,0.20f,1.35f); if (BUTTON_COUNT>16) setP(16,0.82f,0.58f,1.25f); setP(3,0.93f,0.42f,1.25f); setP(4,0.93f,0.75f,1.25f); if (BUTTON_COUNT>19) setP(19,0.84f,0.82f,1.15f); setP(2,0.78f,0.22f,1.15f); setP(5,0.74f,0.85f,1.15f); setP(6,0.93f,0.60f,1.15f); }\n}\nvoid ToolRect(int t, float *x, float *y, float *w, float *h)\n{\n    const float u = s_H / 720.0f;\n    const float widths[TOOL_COUNT] = { 62.0f, 62.0f, 130.0f, 120.0f, 105.0f, 105.0f };')
    tt = tt.replace(
        '            else if (tool == TOOL_BIGGER)\n                Rescale(s_selected, 1.1f);\n            else if (tool == TOOL_RESET)\n            {\n                ResetLayout();\n                s_selected = -1;\n            }',
        '            else if (tool == TOOL_BIGGER)\n                Rescale(s_selected, 1.1f);\n            else if (tool == TOOL_PROFILE) {\n                s_inGameProfile = (s_inGameProfile + 1) % 4; ApplyInGameProfile(s_inGameProfile);\n                if (s_inGameProfile == 3) { Dvar_SetBoolByName("bo1_touch_adsfire", true); Dvar_SetBoolByName("bo1_touch_prone", true); Dvar_SetBoolByName("bo1_touch_sticks", true); }\n                s_selected = -1;\n            } else if (tool == TOOL_CODM) {\n                const bool on = !(bo1_touch_adsfire && bo1_touch_adsfire->current.enabled);\n                Dvar_SetBoolByName("bo1_touch_adsfire", on); Dvar_SetBoolByName("bo1_touch_prone", on); Dvar_SetBoolByName("bo1_touch_sticks", on);\n            } else if (tool == TOOL_RESET) { ResetLayout(); s_inGameProfile = 0; s_selected = -1; }')
    tt = tt.replace(
        '    bo1_touch_autohide = _Dvar_RegisterBool("bo1_touch_autohide", true, 1u, "T5Jool: nasconde i comandi touch quando si usa un controller");',
        '    bo1_touch_autohide = _Dvar_RegisterBool("bo1_touch_autohide", true, 1u, "T5Jool: nasconde i comandi touch quando si usa un controller");\n    bo1_touch_prone = _Dvar_RegisterBool("bo1_touch_prone", true, 1u, "T5Jool: dedicated CODM prone button");\n    bo1_touch_deadzone = _Dvar_RegisterFloat("bo1_touch_deadzone", 0.10f, 0.01f, 0.35f, 1u, "T5Jool: stick deadzone");\n    bo1_touch_stick_sens = _Dvar_RegisterFloat("bo1_touch_stick_sens", 1.0f, 0.5f, 2.5f, 1u, "T5Jool: stick sensitivity");')
    tt = tt.replace("    const float stickR = StickRadius();", "    static unsigned s_proneUntil = 0;\n    const float stickR = StickRadius();", 1)
    tt = tt.replace("            if (b.trigger == 2)\n                pad->bRightTrigger = 255;",
                    "            if (b.trigger == 2)\n                pad->bRightTrigger = 255;\n            if (b.trigger == 4)\n                s_proneUntil = SDL_GetTicks() + 420;")
    tt = tt.replace("            if (len > 1.0f)\n            {\n                vx /= len;\n                vy /= len;\n            }",
                    "            const float dz = bo1_touch_deadzone ? bo1_touch_deadzone->current.value : 0.10f;\n            const float sens = bo1_touch_stick_sens ? bo1_touch_stick_sens->current.value : 1.0f;\n            if (len <= dz) { vx = 0.0f; vy = 0.0f; }\n            else { float norm = ((len - dz) / (1.0f - dz)) * sens; if (norm > 1.0f) norm = 1.0f; vx = (vx / len) * norm; vy = (vy / len) * norm; }")
    tt = tt.replace("            pad->sThumbLY = (SHORT)(-vy * 32767.0f);\n        }\n    }\n    return true;",
                    "            pad->sThumbLY = (SHORT)(-vy * 32767.0f);\n        }\n    }\n    if (s_proneUntil && (int)(s_proneUntil - SDL_GetTicks()) > 0) pad->wButtons |= XINPUT_GAMEPAD_B; else s_proneUntil = 0;\n    return true;")
    tt = tt.replace('const float textW = (float)R_TextWidth(s_toolLabels[t], 0x7FFFFFFF, font) * sc;',
                    'const char *profs[4] = { "Default", "2-Thumb", "3-Claw", "CODM 4F" };\n                const char *lbl = (t == TOOL_PROFILE) ? profs[s_inGameProfile] : s_toolLabels[t];\n                const float textW = (float)R_TextWidth(lbl, 0x7FFFFFFF, font) * sc;')
    tt = tt.replace('R_AddCmdDrawText((char *)s_toolLabels[t],', 'R_AddCmdDrawText((char *)lbl,')
    tt = tt.replace('if (s_buttons[i].icon == ICON_L3 || s_buttons[i].icon == ICON_R3)', 'if (s_buttons[i].icon == ICON_L3 || s_buttons[i].icon == ICON_R3 || s_buttons[i].icon == ICON_PRONE)')
    tt = tt.replace('const char *label = s_buttons[i].icon == ICON_L3 ? "L3" : "R3";', 'const char *label = s_buttons[i].icon == ICON_L3 ? "L3" : s_buttons[i].icon == ICON_R3 ? "R3" : "PRN";')
    tt = tt.replace('            if (i < BUTTON_COUNT)\n                Circle(Mat(s_icons[s_buttons[i].icon], "t5jool_touch_icon"), cx, cy, r, eicon);',
                    '            if (i < BUTTON_COUNT) {\n                Circle(Mat(s_icons[s_buttons[i].icon], "t5jool_touch_icon"), cx, cy, r, eicon);\n                if (s_buttons[i].icon == ICON_L3 || s_buttons[i].icon == ICON_R3 || s_buttons[i].icon == ICON_PRONE) {\n                    static Font_s *efont; if (!efont) efont = R_RegisterFont("fonts/normalFont", 0);\n                    if (efont) { const char *elbl = s_buttons[i].icon == ICON_L3 ? "L3" : s_buttons[i].icon == ICON_R3 ? "R3" : "PRN"; const int efh = R_TextHeight(efont); const float epx = 0.75f * r, esc = efh > 0 ? epx / (float)efh : 1.0f; const float etw = (float)R_TextWidth(elbl, 0x7FFFFFFF, efont) * esc; R_AddCmdDrawText((char *)elbl, 0x7FFFFFFF, efont, cx - etw * 0.5f, cy + epx * 0.38f, esc, esc, 0.0f, eicon, 0); }\n                }\n            }')
open("src/t5/t5_touch.cpp", "w").write(tt)
print("[4/8] t5_touch.cpp")

# 5. src/t5/t5_modmenu.cpp
mm = open("src/t5/t5_modmenu.cpp").read()
if '#include "t5_touch.h"' not in mm:
    mm = mm.replace('#include "t5_camo.h"', '#include "t5_camo.h"\n#include "t5_touch.h"', 1)
mm = mm.replace('_Dvar_RegisterBool("bo1_modmenu", false,', '_Dvar_RegisterBool("bo1_modmenu", true,')
if "DvarSetAny(" not in mm:
    h = (
        "int DvarInt(const char *n, int fb = 0) { const dvar_t *d = Dvar_FindVar(n); return !d ? fb : d->type == DVAR_TYPE_INT ? d->current.integer : d->type == DVAR_TYPE_FLOAT ? (int)d->current.value : d->type == DVAR_TYPE_BOOL ? (d->current.enabled ? 1 : 0) : fb; }\n"
        "float DvarFloat(const char *n, float fb = 0.0f) { const dvar_t *d = Dvar_FindVar(n); return !d ? fb : d->type == DVAR_TYPE_FLOAT ? d->current.value : d->type == DVAR_TYPE_INT ? (float)d->current.integer : d->type == DVAR_TYPE_BOOL ? (d->current.enabled ? 1.0f : 0.0f) : fb; }\n"
        "void DvarSetAny(const char *n, float v) { const dvar_t *d = Dvar_FindVar(n); if (!d) return; if (d->type == DVAR_TYPE_BOOL) Dvar_SetBoolByName(n, v != 0.0f); else if (d->type == DVAR_TYPE_INT) Dvar_SetIntByName(n, (int)v); else if (d->type == DVAR_TYPE_FLOAT) Dvar_SetFloatByName(n, v); }\n"
    )
    mm = mm.replace("bool DvarOn(const char *name)", h + "bool DvarOn(const char *name)", 1)
mm = re.sub(r"enum Page \{[^}]+\};", "enum Page { MAIN, PLAYER, WEAPONS, GIVE, GAME, VIEW, ZOMBIES, SETTINGS_A54 };", mm, count=1)
if "A54_CODM" not in mm:
    mm = re.sub(r"(GO_ZOMBIES[^\n]*\n).*?(GIVE_WEAPON = 1000,)", r"\1    GO_SETTINGS_A54, A54_APPLY_FIX, A54_FPS, A54_SHADOW, A54_FX, A54_VIEWDIST, A54_CODM, A54_OPACITY, A54_EDIT_TOUCH,\n    \2", mm, flags=re.DOTALL, count=1)
mm = re.sub(r"    case MAIN:.*?    case PLAYER:",
    '    case MAIN:\n        add("A54 & Performance Settings", ">", GO_SETTINGS_A54);\n        add("In-Game Touch Layout Editor", "", A54_EDIT_TOUCH);\n        if (ent) {\n            add("Player", ">", GO_PLAYER); add("Weapons", ">", GO_WEAPONS); add("Game", ">", GO_GAME); add("View and position", ">", GO_VIEW);\n#ifdef KISAK_SP\n            if (Com_IsZombieMap(Dvar_GetString("mapname"))) add("Zombies", ">", GO_ZOMBIES);\n#endif\n        }\n        add("Close", "", CLOSE);\n        break;\n    case PLAYER:', mm, flags=re.DOTALL, count=1)
a54_c = ('    case SETTINGS_A54: {\n        const int fps = DvarInt("com_maxfps", 40), dist = DvarInt("t5_viewDistance", 0);\n'
         '        const int fx = (int)(DvarFloat("fx_density", 1.0f) * 100.0f + 0.5f), op = (int)(DvarFloat("bo1_touch_opacity", 0.45f) * 100.0f + 0.5f);\n'
         '        add("Apply A54 Anti-Stutter (40 FPS)", "", A54_APPLY_FIX);\n'
         '        add("Target Frame Rate", fps == 0 ? "Unlimited" : (std::to_string(fps) + " FPS"), A54_FPS);\n'
         '        add("Dynamic Shadows", OnOff(DvarOn("sm_enable")), A54_SHADOW);\n'
         '        add("Effects Density", std::to_string(fx) + "%", A54_FX);\n'
         '        add("View Distance", dist == 0 ? "Full" : std::to_string(dist), A54_VIEWDIST);\n'
         '        add("CODM Extra Controls", OnOff(DvarOn("bo1_touch_adsfire") || DvarOn("bo1_touch_prone")), A54_CODM);\n'
         '        add("Touch Opacity", std::to_string(op) + "%", A54_OPACITY);\n'
         '        add("Edit Touch Layout Now", "", A54_EDIT_TOUCH);\n        add("Back", "", BACK);\n        break;\n    }')
if "case SETTINGS_A54:" in mm:
    mm = re.sub(r"    case SETTINGS_A54:.*?    if \(s_cursor >=", a54_c + "\n    }\n    if (s_cursor >=", mm, flags=re.DOTALL, count=1)
else:
    mm = mm.replace('        add("Back", "", BACK);\n        break;\n    }', '        add("Back", "", BACK);\n        break;\n' + a54_c + '\n    }', 1)
a54_a = (
    '    case GO_SETTINGS_A54: Go(SETTINGS_A54); return;\n'
    '    case A54_APPLY_FIX:\n'
    '        DvarSetAny("com_maxfps", 40.0f); DvarSetAny("r_picmip_manual", 1.0f); DvarSetAny("r_picmip", 2.0f); DvarSetAny("r_picmip_bump", 3.0f); DvarSetAny("r_picmip_spec", 3.0f);\n'
    '        DvarSetAny("sm_enable", 0.0f); DvarSetAny("r_dof_enable", 0.0f); DvarSetAny("r_glow", 0.0f); DvarSetAny("fx_marks", 0.0f); DvarSetAny("r_aaSamples", 1.0f);\n'
    '        DvarSetAny("r_texFilterAnisoMax", 2.0f); DvarSetAny("r_lodScaleRigid", 2.0f); DvarSetAny("r_lodScaleSkinned", 2.0f); DvarSetAny("cg_brass", 0.0f);\n'
    '        DvarSetAny("ragdoll_max_simulating", 0.0f); DvarSetAny("t5_viewDistance", 2000.0f); DvarSetAny("fx_density", 0.35f);\n'
    '        Notice("A54 Anti-Stutter Applied (40 FPS, Mali-G68 Tuned)"); return;\n'
    '    case A54_FPS: { const int f[] = { 30, 40, 45, 60, 0 }; int cur = DvarInt("com_maxfps", 40), idx = 1; for (int i=0;i<5;++i) if (f[i]==cur){idx=i;break;} idx=(idx+(dir<0?4:1))%5; DvarSetAny("com_maxfps", (float)f[idx]); Notice(f[idx]==0?"FPS: Unlimited":"FPS Limit: "+std::to_string(f[idx])); return; }\n'
    '    case A54_SHADOW: { bool c = DvarOn("sm_enable"); DvarSetAny("sm_enable", c ? 0.0f : 1.0f); Notice(std::string("Shadows: ") + (c ? "OFF" : "ON")); return; }\n'
    '    case A54_FX: { const float v[]={0.35f,0.6f,1.0f}; float c=DvarFloat("fx_density",1.0f); int i=c<0.45f?0:(c<0.8f?1:2); i=(i+(dir<0?2:1))%3; DvarSetAny("fx_density",v[i]); Notice("Effects Density: "+std::to_string((int)(v[i]*100.0f))+"%"); return; }\n'
    '    case A54_VIEWDIST: { const int d[]={1200,2000,3500,6000,0}; int c=DvarInt("t5_viewDistance",0), idx=1; for(int i=0;i<5;++i) if(d[i]==c){idx=i;break;} idx=(idx+(dir<0?4:1))%5; DvarSetAny("t5_viewDistance",(float)d[idx]); Notice("View Distance: "+(d[idx]==0?"Full":std::to_string(d[idx]))); return; }\n'
    '    case A54_CODM: { bool on=!(DvarOn("bo1_touch_adsfire")||DvarOn("bo1_touch_prone")); DvarSetAny("bo1_touch_adsfire",on?1.0f:0.0f); DvarSetAny("bo1_touch_prone",on?1.0f:0.0f); DvarSetAny("bo1_touch_sticks",on?1.0f:0.0f); Notice(std::string("CODM Extra Controls: ")+(on?"ON":"OFF")); return; }\n'
    '    case A54_OPACITY: { float c=DvarFloat("bo1_touch_opacity",0.45f)+(dir<0?-0.15f:0.15f); if(c>1.0f)c=0.25f; if(c<0.25f)c=1.0f; DvarSetAny("bo1_touch_opacity",c); Notice("Touch Opacity: "+std::to_string((int)(c*100.0f+0.5f))+"%"); return; }\n'
    '    case A54_EDIT_TOUCH: s_open = false; BO1Touch_StartEdit(); return;\n'
)
mm = re.sub(r"    switch \(id\)\n    \{\n.*?    case GO_PLAYER:", "    switch (id)\n    {\n" + a54_a + "    case GO_PLAYER:", mm, flags=re.DOTALL, count=1)
for k in ("GO_PLAYER", "GO_WEAPONS", "GO_GAME", "GO_VIEW"):
    mm = mm.replace(f"case {k}: Go(", f"case {k}: if (!ent) return; Go(")
mm = mm.replace("    gentity_s *ent = HostPlayer();\n    if (!ent) { s_open = false; return; }", "    gentity_s *ent = HostPlayer();")
mm = re.sub(r"    if \(!HostPlayer\(\)\)\n    \{\n        Notice[^\n]*\n[^\n]*\n        return;\n    \}", "    // A54 settings available in any match", mm, count=1)
mm = mm.replace("    gentity_s *ent = HostPlayer();\n    if (!ent)\n        s_open = false;", "    gentity_s *ent = HostPlayer();")
mm = mm.replace("if (touchButton && ent)", "if (touchButton)").replace("if (!s_open || !ent)\n        return;", "if (!s_open)\n        return;")
mm = re.sub(r'static const char \*const titles\[\] = \{[^}]+\};', 'static const char *const titles[] = { "", "PLAYER", "WEAPONS", "GIVE A WEAPON", "GAME", "VIEW AND POSITION", "ZOMBIES", "GALAXY A54 SETTINGS" };', mm, count=1)
open("src/t5/t5_modmenu.cpp", "w").write(mm)
print("[5/8] t5_modmenu.cpp")

# 6. T5Settings.java
ts = open("android/app/src/main/java/com/joolace/t5jool/T5Settings.java").read()
ts = ts.replace('{ "100% (native)", "90%", "80%", "75%", "67%", "58%", "50%" };\n    static final int[] RES_VALUES = { 100, 90, 80, 75, 67, 58, 50 };',
                '{ "100% (native)", "85%", "75%", "66%", "50%", "40%" };\n    static final int[] RES_VALUES = { 100, 85, 75, 66, 50, 40 };')
ts = ts.replace('static final String[] QUALITY_LABELS = { "Low", "Medium", "High", "Potato" }; // 3 in fondo: i valori salvati restano validi\n    static final String[] FPS_LABELS = { "30", "45", "60", "90", "120", "Unlimited" };\n    static final int[] FPS_VALUES = { 30, 45, 60, 90, 120, 0 };',
                'static final String[] QUALITY_LABELS = { "Low", "Medium", "High", "Potato", "Ultra Potato", "Extreme Perf (A54)" };\n    static final String[] FPS_LABELS = { "30", "40 (A54 Rec.)", "45", "60", "90", "120", "Unlimited" };\n    static final int[] FPS_VALUES = { 30, 40, 45, 60, 90, 120, 0 };')
ts = ts.replace('static final String[] LSFG_FLOW_LABELS = { "100%", "75%", "50%" };\n    static final String[] LSFG_FLOW_VALUES = { "1.0", "0.75", "0.5" };',
                'static final String[] LSFG_FLOW_LABELS = { "100%", "75%", "50%", "40% (Mali A54)", "25% (Fastest)" };\n    static final String[] LSFG_FLOW_VALUES = { "1.0", "0.75", "0.5", "0.4", "0.25" };')
ts = ts.replace("Math.min(lsfgFlow, 2)", "Math.min(lsfgFlow, LSFG_FLOW_VALUES.length - 1)")
ts = re.sub(r"boolean touchAdsFire = (?:false|true);", "boolean touchAdsFire = true;", ts)
ts = re.sub(r"boolean touchSticks = (?:false|true);", "boolean touchSticks = true;", ts)
ts = re.sub(r"boolean modMenu = (?:false|true);", "boolean modMenu = true;", ts)
if "boolean touchProne" not in ts:
    ts = re.sub(r"(boolean touchSticks = true;[^\n]*)", r"\1\n    boolean touchProne = true;", ts, count=1)
ts = re.sub(r's\.touchAdsFire = p\.getBoolean\("touchAdsFire", (?:false|true)\);', 's.touchAdsFire = p.getBoolean("touchAdsFire", true);', ts)
ts = re.sub(r's\.touchSticks = p\.getBoolean\("touchSticks", (?:false|true)\);', 's.touchSticks = p.getBoolean("touchSticks", true);', ts)
if "s.touchProne" not in ts:
    ts = ts.replace('s.touchSticks = p.getBoolean("touchSticks", true);', 's.touchSticks = p.getBoolean("touchSticks", true);\n        s.touchProne = p.getBoolean("touchProne", true);', 1)
ts = re.sub(r's\.modMenu = p\.getBoolean\("modMenu", (?:false|true)\);', 's.modMenu = p.getBoolean("modMenu", true);', ts)
if '.putBoolean("touchProne"' not in ts:
    ts = ts.replace('.putBoolean("touchSticks", touchSticks)', '.putBoolean("touchSticks", touchSticks)\n            .putBoolean("touchProne", touchProne)', 1)
if '"bo1_touch_prone"' not in ts:
    ts = ts.replace('set(a, "bo1_touch_sticks", touchSticks ? "1" : "0");', 'set(a, "bo1_touch_sticks", touchSticks ? "1" : "0");\n        set(a, "bo1_touch_prone", touchProne ? "1" : "0");', 1)
if "DXVK_ASYNC=1" not in ts:
    ts = ts.replace('a.add("--t5-env=T5_VK_FAIL_FILE=" + vulkanFailed(ctx).getAbsolutePath());',
                    'a.add("--t5-env=T5_VK_FAIL_FILE=" + vulkanFailed(ctx).getAbsolutePath());\n        a.add("--t5-env=DXVK_ASYNC=1");\n        a.add("--t5-env=DXVK_NUM_COMPILER_THREADS=4");')
if "case 5:" not in ts:
    ts = ts.replace("        switch (quality) {\n            case 3:",
        '        switch (quality) {\n'
        '            case 4: set(a,"r_picmip","3"); set(a,"r_picmip_bump","3"); set(a,"r_picmip_spec","3"); set(a,"sm_enable","0"); set(a,"r_dof_enable","0"); set(a,"r_glow","0"); set(a,"r_distortion","0"); set(a,"fx_marks","0"); set(a,"fx_marks_ents","0"); set(a,"r_aaSamples","1"); set(a,"r_texFilterAnisoMax","1"); set(a,"r_lodScaleRigid","3"); set(a,"r_lodScaleSkinned","3"); set(a,"r_picmip_water","1"); set(a,"r_dlightLimit","0"); set(a,"cg_brass","0"); set(a,"ragdoll_max_simulating","0"); set(a,"r_foliage","0"); break;\n'
        '            case 5: set(a,"r_picmip","2"); set(a,"r_picmip_bump","3"); set(a,"r_picmip_spec","3"); set(a,"sm_enable","0"); set(a,"r_dof_enable","0"); set(a,"r_glow","0"); set(a,"fx_marks","0"); set(a,"r_aaSamples","1"); set(a,"r_texFilterAnisoMax","2"); set(a,"r_lodScaleRigid","2"); set(a,"r_lodScaleSkinned","2"); set(a,"cg_brass","0"); set(a,"ragdoll_max_simulating","0"); break;\n'
        '            case 3:')
open("android/app/src/main/java/com/joolace/t5jool/T5Settings.java", "w").write(ts)
print("[6/8] T5Settings.java")

# 7. LauncherActivity.java
la = open("android/app/src/main/java/com/joolace/t5jool/LauncherActivity.java").read()
la = la.replace("Math.min(3, mSettings.quality)", "Math.min(T5Settings.QUALITY_LABELS.length - 1, mSettings.quality)")
if "GALAXY A54 MALI-G68 OPTIMISED EDITION" not in la:
    la = la.replace("titles.addView(titleRow);", 'titles.addView(titleRow);\n        TextView badge = mono("⚡ GALAXY A54 MALI-G68 OPTIMISED EDITION", 10, Color.rgb(255, 100, 80));\n        badge.setPadding(0, dp(4), 0, 0); titles.addView(badge);', 1)
if "A54 ANTI-STUTTER" not in la:
    la = la.replace('right.addView(infoCard(0, "GRAPHICS",', 'right.addView(infoCard(0, "A54 ANTI-STUTTER", "Mali-G68 Async + Cortex-A78 Active\\nCODM Touch & In-Game Menu Ready", OK_GREEN, v -> openSettings(1)), infoLp());\n        right.addView(infoCard(0, "GRAPHICS",', 1)
if "Galaxy A54 (40 FPS)" not in la:
    la = la.replace('{ "Potato", "Battery", "Balanced", "Quality", "Smooth" };', '{ "Galaxy A54 (40 FPS)", "Potato", "Battery", "Balanced", "Quality", "Smooth" };')
    la = la.replace('private static final String[] PRESET_HINTS = {', 'private static final String[] PRESET_HINTS = {\n        "720p FSR, locked 40 FPS, Mali-G68 anti-stutter & Cortex-A78 + CODM controls",')
    la = la.replace("switch (p) {\n            case 0: h = nearestHeight(360); mSettings.quality = 3; mSettings.fps = 30; mSettings.postAa = 0; mSettings.effects = 2; mSettings.viewDistance = 3; break;\n            case 1: h = nearestHeight(720); mSettings.quality = 0; mSettings.fps = 30; mSettings.postAa = 0; mSettings.effects = 1; mSettings.viewDistance = 1; break;\n            case 2: h = nearestHeight(900); mSettings.quality = 1; mSettings.fps = 60; mSettings.postAa = 1; mSettings.effects = 0; mSettings.viewDistance = 0; break;\n            case 3: h = 0; mSettings.quality = 2; mSettings.fps = 60; mSettings.postAa = 1; mSettings.effects = 0; mSettings.viewDistance = 0; break;\n            default: h = nearestHeight(720); mSettings.quality = 1; mSettings.fps = 120; mSettings.postAa = 1; mSettings.effects = 1; mSettings.viewDistance = 0; break;\n        }\n        mSettings.renderHeight = h;\n        mSettings.resolution = h == 0 || screen[1] <= 0 ? 100 : Math.round(h * 100f / screen[1]);\n        mSettings.upscaler = 0;\n        if (p == 0) {",
        "switch (p) {\n            case 0: h = nearestHeight(720); mSettings.quality = 5; mSettings.fps = 40; mSettings.upscaler = 1; mSettings.sharpness = 150; mSettings.postAa = 0; mSettings.effects = 2; mSettings.viewDistance = 3; mSettings.shadows = 1; mSettings.modelDetail = 4; mSettings.modMenu = true; mSettings.touchAdsFire = true; mSettings.touchSticks = true; mSettings.touchProne = true; mSettings.lsfg = false; break;\n            case 1: h = nearestHeight(360); mSettings.quality = 3; mSettings.fps = 30; mSettings.postAa = 0; mSettings.effects = 2; mSettings.viewDistance = 3; break;\n            case 2: h = nearestHeight(720); mSettings.quality = 0; mSettings.fps = 30; mSettings.postAa = 0; mSettings.effects = 1; mSettings.viewDistance = 1; break;\n            case 3: h = nearestHeight(900); mSettings.quality = 1; mSettings.fps = 60; mSettings.postAa = 1; mSettings.effects = 0; mSettings.viewDistance = 0; break;\n            case 4: h = 0; mSettings.quality = 2; mSettings.fps = 60; mSettings.postAa = 1; mSettings.effects = 0; mSettings.viewDistance = 0; break;\n            default: h = nearestHeight(720); mSettings.quality = 1; mSettings.fps = 120; mSettings.postAa = 1; mSettings.effects = 1; mSettings.viewDistance = 0; break;\n        }\n        mSettings.renderHeight = h;\n        mSettings.resolution = h == 0 || screen[1] <= 0 ? 100 : Math.round(h * 100f / screen[1]);\n        if (p != 0) mSettings.upscaler = 0;\n        if (p == 1) {")
if "mSettings.touchProne = true;" not in la:
    la = la.replace("mSettings.touchSticks = true;", "mSettings.touchSticks = true; mSettings.touchProne = true;", 1)
if "Galaxy A54 LSFG Tune" not in la:
    la = la.replace('toggle("Performance mode", "A lighter model: faster, slightly lower quality", mSettings.lsfgPerformance,\n                    v -> mSettings.lsfgPerformance = v != 0);',
                    'toggle("Performance mode", "A lighter model: faster, slightly lower quality", mSettings.lsfgPerformance,\n                    v -> mSettings.lsfgPerformance = v != 0);\n                card("Apply Galaxy A54 LSFG Tune (40 -> 80 FPS)", "Sets 2x Multiplier, 40% Flow Scale & Performance Mode for Mali-G68", null, chevron(), v -> { mSettings.fps = 40; mSettings.lsfgMultiplier = 0; mSettings.lsfgFlow = 3; mSettings.lsfgPerformance = true; mSettings.save(this); toast("Mali-G68 LSFG Tune Applied (40 FPS x 2 = 80 FPS)"); showSettings(); });')
if "Dedicated PRONE button" not in la:
    la = la.replace('toggle("L3 and R3 buttons",', 'toggle("Dedicated PRONE button", "COD Mobile style prone / drop-shot touch button", mSettings.touchProne, v -> mSettings.touchProne = v != 0);\n        toggle("L3 and R3 buttons",', 1)
open("android/app/src/main/java/com/joolace/t5jool/LauncherActivity.java", "w").write(la)
print("[7/8] LauncherActivity.java")

# 8. TouchLayoutView.java (surgical)
tl = open("android/app/src/main/java/com/joolace/t5jool/TouchLayoutView.java").read()
if '"PRONE"' not in tl:
    tl = tl.replace("        { 330, 380, 40, 0 },", "        { 330, 380, 40, 0 },\n        { -250, 470, 30, 0 }, { 500, 230, 30, 0 }, { 150, 420, 34, 0 },")
    tl = tl.replace('"RIGHT", "AIM+FIRE" };', '"RIGHT", "AIM+FIRE", "L3", "R3", "PRONE" };')
    tl = tl.replace("private static final int STICK = 11, COUNT = 18;", "private static final int STICK = 11, COUNT = 21;")
if "cycleProfile()" not in tl:
    tl = tl.replace('private static final String[] TOOLS = { "-", "+", "Reset", "Done" };',
                    'private static final String[] TOOLS = { "Grid", "-", "+", "Reset", "Profile", "Done" };')
    tl = tl.replace("private int mSelected = -1;",
                    "private int mSelected = -1, mActiveProfile = 0;\n    private boolean mGridSnapping = true;")
    tl = tl.replace("    private void reset() {",
        "    private void cycleProfile() {\n        mActiveProfile = (mActiveProfile + 1) % 4; reset();\n"
        "        if (mActiveProfile == 1) { mMoved[0]=true;mNx[0]=0.88f;mNy[0]=0.72f;mScale[0]=1.25f; mMoved[1]=true;mNx[1]=0.76f;mNy[1]=0.76f;mScale[1]=1.15f; mMoved[17]=true;mNx[17]=0.84f;mNy[17]=0.48f;mScale[17]=1.10f; }\n"
        "        else if (mActiveProfile == 2) { mMoved[3]=true;mNx[3]=0.90f;mNy[3]=0.22f;mScale[3]=1.20f; mMoved[0]=true;mNx[0]=0.90f;mNy[0]=0.65f;mScale[0]=1.30f; mMoved[1]=true;mNx[1]=0.78f;mNy[1]=0.68f;mScale[1]=1.10f; mMoved[12]=true;mNx[12]=0.12f;mNy[12]=0.25f;mScale[12]=1.35f; }\n"
        "        else if (mActiveProfile == 3) { mMoved[12]=true;mNx[12]=0.12f;mNy[12]=0.22f;mScale[12]=1.40f; mMoved[1]=true;mNx[1]=0.88f;mNy[1]=0.20f;mScale[1]=1.35f; mMoved[17]=true;mNx[17]=0.82f;mNy[17]=0.58f;mScale[17]=1.25f; mMoved[3]=true;mNx[3]=0.93f;mNy[3]=0.42f;mScale[3]=1.25f; mMoved[4]=true;mNx[4]=0.93f;mNy[4]=0.75f;mScale[4]=1.25f; mMoved[20]=true;mNx[20]=0.84f;mNy[20]=0.82f;mScale[20]=1.15f; mMoved[2]=true;mNx[2]=0.78f;mNy[2]=0.22f;mScale[2]=1.15f; mMoved[5]=true;mNx[5]=0.74f;mNy[5]=0.85f;mScale[5]=1.15f; mMoved[6]=true;mNx[6]=0.93f;mNy[6]=0.60f;mScale[6]=1.15f; }\n"
        "    }\n    private void reset() {")
    tl = tl.replace("float[] widths = { 70, 70, 130, 130 };", "float[] widths = { 84, 62, 62, 100, 134, 100 };")
    tl = tl.replace("        for (int t = 0; t < TOOLS.length; ++t) {\n            boolean off = t < 2 && mSelected < 0;\n            mPaint.setStyle(Paint.Style.FILL);\n            mPaint.setColor(t == 3 ? ACCENT : Color.rgb(40, 38, 40));\n            mPaint.setAlpha(off ? 100 : 235);\n            c.drawRoundRect(mToolRects[t], 10 * s, 10 * s, mPaint);\n            mPaint.setColor(Color.WHITE);\n            mPaint.setAlpha(off ? 110 : 255);\n            mPaint.setTextSize(28 * s);\n            c.drawText(TOOLS[t], mToolRects[t].centerX(), mToolRects[t].centerY() + 10 * s, mPaint);\n        }",
        '        String[] profs = { "Default", "2-Thumb", "3-Claw", "CODM 4F" };\n'
        '        for (int t = 0; t < TOOLS.length; ++t) {\n'
        '            boolean off = (t == 1 || t == 2) && mSelected < 0;\n'
        '            mPaint.setStyle(Paint.Style.FILL);\n'
        '            mPaint.setColor(t == 5 ? ACCENT : (t == 0 && mGridSnapping) ? Color.rgb(30, 100, 180) : Color.rgb(40, 38, 40));\n'
        '            mPaint.setAlpha(off ? 90 : 235); c.drawRoundRect(mToolRects[t], 10 * s, 10 * s, mPaint);\n'
        '            mPaint.setColor(Color.WHITE); mPaint.setAlpha(off ? 100 : 255); mPaint.setTextSize(22 * s);\n'
        '            c.drawText(t == 4 ? profs[mActiveProfile] : TOOLS[t], mToolRects[t].centerX(), mToolRects[t].centerY() + 8 * s, mPaint);\n'
        '        }')
    tl = tl.replace('if (t == 0)\n                            rescale(mSelected, 1 / 1.1f);\n                        else if (t == 1)\n                            rescale(mSelected, 1.1f);\n                        else if (t == 2) {\n                            reset();\n                            mSelected = -1;\n                        } else {\n                            save();',
                    'if (t == 0) mGridSnapping = !mGridSnapping;\n                        else if (t == 1) rescale(mSelected, 1 / 1.1f);\n                        else if (t == 2) rescale(mSelected, 1.1f);\n                        else if (t == 3) { reset(); mActiveProfile = 0; mSelected = -1; }\n                        else if (t == 4) cycleProfile();\n                        else { save();')
    tl = tl.replace("mNx[mSelected] = Math.max(0.02f, Math.min(0.98f, (px + mOffX) / getWidth()));\n                        mNy[mSelected] = Math.max(0.02f, Math.min(0.98f, (py + mOffY) / getHeight()));",
                    "float tx = px + mOffX, ty = py + mOffY, midX = getWidth()/2f, midY = getHeight()/2f;\n                        if (mGridSnapping) { if (Math.abs(tx-midX)<18) tx=midX; if (Math.abs(ty-midY)<18) ty=midY; }\n                        mNx[mSelected] = Math.max(0.04f, Math.min(0.96f, tx / getWidth())); mNy[mSelected] = Math.max(0.06f, Math.min(0.94f, ty / getHeight()));")
open("android/app/src/main/java/com/joolace/t5jool/TouchLayoutView.java", "w").write(tl)
print("[8/8] TouchLayoutView.java")
print("ALL 8 FILES DONE!")