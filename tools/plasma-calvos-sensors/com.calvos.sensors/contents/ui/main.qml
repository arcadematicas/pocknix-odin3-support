import QtQuick
import QtQuick.Layouts
import org.kde.plasma.plasmoid
import org.kde.plasma.plasma5support as Plasma5Support
import org.kde.plasma.components as PlasmaComponents3
import org.kde.kirigami as Kirigami

PlasmoidItem {
    id: root

    property string cpuText: "CPU  --"
    property string gpuText: "GPU  --"
    property string fanText: "FAN  --"
    property string ramText: "RAM  --"

    preferredRepresentation: fullRepresentation

    fullRepresentation: Item {
        implicitWidth: Kirigami.Units.gridUnit * 13
        implicitHeight: layout.implicitHeight + Kirigami.Units.largeSpacing * 2

        ColumnLayout {
            id: layout
            anchors.fill: parent
            anchors.margins: Kirigami.Units.largeSpacing
            spacing: Kirigami.Units.smallSpacing

            PlasmaComponents3.Label {
                text: "CalvOS Sensors"
                font.bold: true
                Layout.fillWidth: true
            }

            PlasmaComponents3.Label {
                text: root.cpuText
                Layout.fillWidth: true
                elide: Text.ElideRight
            }
            PlasmaComponents3.Label {
                text: root.gpuText
                Layout.fillWidth: true
                elide: Text.ElideRight
            }
            PlasmaComponents3.Label {
                text: root.fanText
                Layout.fillWidth: true
                elide: Text.ElideRight
            }
            PlasmaComponents3.Label {
                text: root.ramText
                Layout.fillWidth: true
                elide: Text.ElideRight
            }
        }
    }

    Plasma5Support.DataSource {
        id: sensors
        engine: "executable"
        connectedSources: ["/home/deck/.local/bin/pocknix-sensors"]
        interval: 2000

        onNewData: (sourceName, data) => {
            if (data.exitCode !== 0) {
                return;
            }
            try {
                const j = JSON.parse(data.stdout);
                root.cpuText = "CPU  " + j.cpu_temp.toFixed(1) + " °C  " + j.cpu_mhz + " MHz";
                root.gpuText = "GPU  " + j.gpu_temp.toFixed(1) + " °C  " + j.gpu_mhz + " MHz";
                root.fanText = "FAN  " + j.fan_pct + " %";
                root.ramText = "RAM  " + j.mem_used.toFixed(1) + " / " + j.mem_total.toFixed(1) + " GB";
            } catch (e) {
                // keep previous values
            }
        }
    }
}
