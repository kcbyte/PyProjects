async function loadProjects() {
    const res = await fetch("/api/projects");
    const data = await res.json();
    renderProjects(data.projects);
}

function renderProjects(projects) {
    const cal = document.getElementById("calendar");
    cal.innerHTML = "";

    projects.forEach(p => {
        const percent = Math.min(
            (p.progress_points / p.total_points) * 100,
            100
        );

        const row = document.createElement("div");
        row.className = "project-row";

        row.innerHTML = `
            <div class="project-name">${p.name}</div>
            <div class="progress-bar">
                <div class="progress-fill" style="width:${percent}%"></div>
            </div>
            <button onclick="addPoint('${p.id}', 1)">+1</button>
            <button onclick="addPoint('${p.id}', 0.5)">+0.5</button>
        `;

        cal.appendChild(row);
    });
}

async function addPoint(id, points) {
    await fetch(`/api/projects/${id}/add_point`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ points })
    });
    loadProjects();
}

function openNewProject() {
    const name = prompt("Project name?");
    const total = parseInt(prompt("Total points?"));
    const unit = prompt("Unit (days/hours)?");
    const timeframe = parseInt(prompt("Timeframe (days)?"));

    fetch("/api/projects", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
            name,
            total_points: total,
            unit,
            timeframe_days: timeframe
        })
    }).then(loadProjects);
}

loadProjects();