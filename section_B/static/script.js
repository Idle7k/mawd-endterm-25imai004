const statusText = document.getElementById("status");
const studentList = document.getElementById("studentList");

async function loadStudents() {
  studentList.textContent = "";
  statusText.textContent = "";

  try {
    const response = await fetch("/students");
    if (!response.ok) throw new Error(`HTTP ${response.status}`);
    const students = await response.json();

    students.forEach((s) => {
      const li = document.createElement("li");
      li.textContent = `${s.name} (${s.city}) - ${s.marks}`;
      studentList.append(li);
    });
  } catch (error) {
    statusText.textContent = "Could not load students.";
    console.error(error);
  }
}

document.getElementById("loadBtn").addEventListener("click", loadStudents);
