package com.android.camera.setting.api;
import android.util.Pair; import java.util.*;
public abstract class CameraPreference {
    protected String mKey, mDefaultValue, mDisplayTitle, mValue;
    public String getKey(){return mKey;}
    public java.util.concurrent.CopyOnWriteArrayList<HashMap<String, Object>> getDataItems(){return null;}
    public void setDisplayTitle(String s){}
    public abstract <T> T getCurrentData();
    public abstract HashMap<String, Object> getCurrentItem();
    public abstract <T> List<T> getPreferenceData();
    public abstract <T> T getPreferenceDataByID(String s);
    public abstract <T> T getValue(Class... c);
    public abstract String getValue();
    public abstract String getValueByTitle(String s);
    public abstract boolean hasOverrideValue();
    public abstract <T> List<T> initPreferenceData(List<String> l);
    // from ConfigurableListPreference / ReadableListPreference
    public abstract void modifyModuleLimit(Pair<String, Set<String>> p);
    public abstract void setDisplayTitle(int i);
    public abstract void setNeedStorage(boolean b);
    public abstract void setNeedStorageGroup(String s);
    public abstract void setPreserveScope(String s);
    public abstract void setScopeGroup(int i);
    public abstract void setUIGroup(int i);
    public abstract HashMap<String, Object> getDataItemByValue(String s);
    public abstract Set<String> getOriginModuleLimits();
    public abstract String getPersistentValue();
    public abstract String getPersistentValue(String a, boolean b, String c);
    public abstract int getScopeGroup();
}
