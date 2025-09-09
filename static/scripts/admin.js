document.addEventListener("DOMContentLoaded", () => {
  // Fetch and render users
  // ⬇️ Create the badge
  const statusBadge = document.createElement("span");
  statusBadge.textContent = user.status;
  statusBadge.classList.add("status-badge");
  statusBadge.classList.add(
    user.status === "blocked" ? "status-blocked" : "status-active"
  );
  statusBadge.classList.add("status");

  // ⬇️ Create initial table cells
  tr.innerHTML = `
        <td>${user.name}</td>
        <td>${user.role}</td>
      `;

  // ⬇️ Add status badge cell
  const statusTd = document.createElement("td");
  statusTd.appendChild(statusBadge);

  // ⬇️ Add toggle block/unblock button
  const actionTd = document.createElement("td");
  actionTd.appendChild(statusBtn);

  // ⬇️ Append all to row
  tr.appendChild(statusTd);
  tr.appendChild(actionTd);
  tbody.appendChild(tr);

  // Example: Add new user
  document.getElementById("add-user-btn")?.addEventListener("click", () => {
    const email = prompt("Enter user email:");
    const password = prompt("Enter password:");
    const role = prompt("Enter role:");

    if (email && password && role) {
      fetch("/admin/add-user", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ email, password, role }),
      })
        .then((res) => res.json())
        .then((data) => {
          alert("User added!");
          location.reload();
        });
    }
  });

  // Example: Edit user role
  document.getElementById("edit-user-btn")?.addEventListener("click", () => {
    const email = prompt("Enter user email to edit:");
    const role = prompt("Enter new role:");

    if (email && role) {
      fetch("/admin/edit-user", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ email, role }),
      })
        .then((res) => res.json())
        .then((data) => {
          alert("User updated!");
          location.reload();
        });
    }
  });

  // Block-Unblock
  document.addEventListener("DOMContentLoaded", () => {
    // Load Users
    fetch("/admin/users")
      .then((res) => res.json())
      .then((users) => {
        const tbody = document.querySelector("#users tbody");
        tbody.innerHTML = "";
        users.forEach((user) => {
          const tr = document.createElement("tr");
          const statusBtn = document.createElement("button");

          // Set button label based on status
          statusBtn.textContent =
            user.status === "blocked" ? "✅ Unblock" : "🚫 Block";
          statusBtn.classList.add("toggle-btn");
          statusBtn.dataset.email = user.name;

          // Attach click handler
          statusBtn.addEventListener("click", () => {
            fetch("/admin/toggle-user", {
              method: "POST",
              headers: { "Content-Type": "application/json" },
              body: JSON.stringify({ email: user.name }),
            })
              .then((res) => res.json())
              .then((result) => {
                if (result.status === "success") {
                  statusBtn.textContent =
                    result.new_status === "blocked" ? "✅ Unblock" : "🚫 Block";
                  const badge = tr.querySelector(".status");
                  badge.textContent = result.new_status;
                  badge.classList.remove("status-active", "status-blocked");
                  badge.classList.add(
                    result.new_status === "blocked"
                      ? "status-blocked"
                      : "status-active"
                  );
                } else {
                  alert("Error: " + result.message);
                }
              });
          });

          tr.innerHTML = `
          <td>${user.name}</td>
          <td>${user.role}</td>
          <td class="status">${user.status}</td>
        `;

          const td = document.createElement("td");
          td.appendChild(statusBtn);
          tr.appendChild(td);
          tbody.appendChild(tr);
        });
      });
  });

  // Load logs
  fetch("/admin/logs")
    .then((res) => res.json())
    .then((logs) => {
      const tbody = document.querySelector("#logs tbody");
      tbody.innerHTML = "";
      logs.forEach((log) => {
        const tr = document.createElement("tr");
        tr.innerHTML = `
          <td>${log.timestamp}</td>
          <td>${log.user}</td>
          <td>${log.action}</td>
        `;
        tbody.appendChild(tr);
      });
    });
});

// View All Users (Refresh Table)
document.getElementById("refresh-users-btn")?.addEventListener("click", () => {
  fetch("/admin/users")
    .then((res) => res.json())
    .then((users) => {
      const tbody = document.querySelector("#users tbody");
      tbody.innerHTML = "";
      users.forEach((user) => {
        const tr = document.createElement("tr");
        tr.innerHTML = `
          <td>${user.name}</td>
          <td>${user.role}</td>
          <td>${user.status}</td>
        `;
        tbody.appendChild(tr);
      });
    });
});
