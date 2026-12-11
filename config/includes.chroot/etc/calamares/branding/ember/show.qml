/* Ember installer slideshow. Based on Debian's Calamares slideshow
 * (Copyright 2015 Teo Mrnjavac, 2018-2019 Jonathan Carter), GPL-3.0-or-later.
 */
import QtQuick 2.0;
import calamares.slideshow 1.0;

Presentation
{
    id: presentation

    Timer {
        interval: 15000
        repeat: true
        onTriggered: presentation.goToNextSlide()
    }

    Slide {
        Image {
            id: background1
            source: "slide1.png"
            width: 467; height: 280
            fillMode: Image.PreserveAspectFit
            anchors.centerIn: parent
        }
        Text {
            anchors.horizontalCenter: background1.horizontalCenter
            anchors.top: background1.bottom
            anchors.topMargin: 16
            text: qsTr("Welcome to Ember.<br/>"+
                  "The rest of the installation is automated and should complete in a few minutes.")
            wrapMode: Text.WordWrap
            width: 600
            horizontalAlignment: Text.Center
        }
    }

    Slide {
        Text {
            anchors.centerIn: parent
            text: qsTr("<b>Safe by default</b><br/><br/>"+
                  "Your disk is encrypted, the firewall is on, and security updates install themselves.<br/>"+
                  "Btrfs snapshots are taken before every software change, so you can roll back.")
            wrapMode: Text.WordWrap
            width: 600
            horizontalAlignment: Text.Center
        }
    }

    Slide {
        Text {
            anchors.centerIn: parent
            text: qsTr("<b>Ready to work</b><br/><br/>"+
                  "LibreOffice, GIMP, Inkscape, Kdenlive and Audacity are already installed.<br/>"+
                  "Warp and VS Code install themselves on first boot. Thousands more apps are in Discover.")
            wrapMode: Text.WordWrap
            width: 600
            horizontalAlignment: Text.Center
        }
    }
}
