// Ember default layout: a top menu bar (launcher, the active
// application's menus, system tray, clock) and a centred floating dock.

var desktops = desktopsForActivity(currentActivity());
for (var j = 0; j < desktops.length; j++) {
    desktops[j].wallpaperPlugin = "org.kde.image";
    desktops[j].currentConfigGroup = ["Wallpaper", "org.kde.image", "General"];
    desktops[j].writeConfig("Image", "file:///usr/share/wallpapers/Ember/");
}

// --- top menu bar ---
var bar = new Panel;
bar.location = "top";
bar.height = Math.round(gridUnit * 1.6);

var launcher = bar.addWidget("org.kde.plasma.kickoff");
launcher.currentConfigGroup = ["General"];
launcher.writeConfig("icon", "ember-logo");

bar.addWidget("org.kde.plasma.appmenu");
bar.addWidget("org.kde.plasma.panelspacer");
bar.addWidget("org.kde.plasma.systemtray");

var clock = bar.addWidget("org.kde.plasma.digitalclock");
clock.currentConfigGroup = ["Appearance"];
clock.writeConfig("showDate", true);
clock.writeConfig("dateDisplayFormat", "BesideTime");
clock.writeConfig("dateFormat", "custom");
clock.writeConfig("customDateFormat", "ddd d MMM");
clock.writeConfig("use24hFormat", 2); // 24-hour clock, whatever the locale

// --- dock ---
var dock = new Panel;
dock.location = "bottom";
dock.height = Math.round(gridUnit * 3);
dock.floating = true;
dock.lengthMode = "fit";
dock.alignment = "center";
dock.hiding = "none";

var tasks = dock.addWidget("org.kde.plasma.icontasks");
tasks.currentConfigGroup = ["General"];
tasks.writeConfig("launchers", [
    "applications:org.kde.dolphin.desktop",
    "applications:firefox-esr.desktop",
    "applications:proton-mail.desktop",
    "applications:org.kde.merkuro.calendar.desktop",
    "applications:libreoffice-writer.desktop",
    "applications:org.kde.konsole.desktop",
    "applications:org.kde.kate.desktop",
    "applications:org.kde.discover.desktop",
    "applications:systemsettings.desktop"
]);
