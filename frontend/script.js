// ---------------- DASHBOARD ----------------

async function loadDashboard() {

    const response = await fetch("/api/dashboard");
    const data = await response.json();

    document.getElementById("aircraftCount").textContent =
        data.aircraft;

    document.getElementById("runwayCount").textContent =
        data.available_runways;

    document.getElementById("totalRunways").textContent =
        data.total_runways;

    document.getElementById("alertCount").textContent =
        data.active_alerts;
}


// ---------------- AIRCRAFT ----------------

async function loadAircraft() {

    const response = await fetch("/api/aircraft");
    const aircraft = await response.json();

    const table =
        document.getElementById("aircraftTable");

    table.innerHTML = "";

    aircraft.forEach(item => {

        const row = document.createElement("tr");

        row.innerHTML = `
            <td>${item.id}</td>
            <td>${item.flight_number}</td>
            <td>${item.aircraft_type}</td>
            <td>${item.status}</td>
            <td>${item.gate || "-"}</td>
            <td>${item.runway || "-"}</td>
        `;

        table.appendChild(row);
    });
}


// ---------------- RUNWAYS ----------------

async function loadRunways() {

    const response = await fetch("/api/runways");
    const runways = await response.json();

    const table =
        document.getElementById("runwayTable");

    table.innerHTML = "";

    runways.forEach(item => {

        const row = document.createElement("tr");

        row.innerHTML = `
            <td>${item.runway_number}</td>
            <td>${item.status}</td>
            <td>${item.aircraft || "-"}</td>
        `;

        table.appendChild(row);
    });
}


// ---------------- ALERTS ----------------

async function loadAlerts() {

    const response = await fetch("/api/alerts");
    const alerts = await response.json();

    const container =
        document.getElementById("alerts");

    container.innerHTML = "";

    alerts.forEach(alert => {

        const div = document.createElement("div");

        div.className = "alert";

        div.innerHTML = `
            <strong>${alert.severity}</strong>
            <p>${alert.message}</p>
            <small>${alert.created_at}</small>
        `;

        container.appendChild(div);
    });
}


// ---------------- ADD AIRCRAFT ----------------

document
    .getElementById("aircraftForm")
    .addEventListener("submit", async function(event) {

        event.preventDefault();

        const aircraft = {

            flight_number:
                document.getElementById("flightNumber").value,

            aircraft_type:
                document.getElementById("aircraftType").value,

            status:
                document.getElementById("aircraftStatus").value,

            gate:
                document.getElementById("gate").value,

            runway:
                document.getElementById("runway").value
        };

        const response = await fetch("/api/aircraft", {

            method: "POST",

            headers: {
                "Content-Type": "application/json"
            },

            body: JSON.stringify(aircraft)

        });

        const result = await response.json();

        alert(result.message || result.error);

        if (response.ok) {

            this.reset();

            loadDashboard();
            loadAircraft();

        }

    });


// ---------------- CREATE ALERT ----------------

document
    .getElementById("alertForm")
    .addEventListener("submit", async function(event) {

        event.preventDefault();

        const alertData = {

            message:
                document.getElementById("alertMessage").value,

            severity:
                document.getElementById("alertSeverity").value
        };

        const response = await fetch("/api/alerts", {

            method: "POST",

            headers: {
                "Content-Type": "application/json"
            },

            body: JSON.stringify(alertData)

        });

        const result = await response.json();

        alert(result.message || result.error);

        if (response.ok) {

            this.reset();

            loadDashboard();
            loadAlerts();

        }

    });


// ---------------- LOAD EVERYTHING ----------------

async function loadAllData() {

    await loadDashboard();
    await loadAircraft();
    await loadRunways();
    await loadAlerts();

}


// Run when page loads

loadAllData();