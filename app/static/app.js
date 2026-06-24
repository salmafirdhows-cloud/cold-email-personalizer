const form = document.querySelector("#personalizer-form");
const statusBadge = document.querySelector("#status");
const button = document.querySelector("#generate-button");
const subject = document.querySelector("#subject");
const emailOutput = document.querySelector("#email-output");
const notesList = document.querySelector("#notes-list");
const copyButton = document.querySelector("#copy-button");

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  setLoading(true);

  const formData = new FormData(form);
  const payload = Object.fromEntries(formData.entries());

  try {
    const response = await fetch("/api/personalize", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });

    const data = await response.json();
    if (!response.ok) {
      throw new Error(data.detail || "Request failed");
    }

    subject.textContent = data.subject;
    emailOutput.textContent = data.email;
    notesList.innerHTML = "";
    data.personalization_notes.forEach((note) => {
      const item = document.createElement("li");
      item.textContent = note;
      notesList.appendChild(item);
    });

    statusBadge.textContent = data.demo_mode ? "Demo mode" : "Generated";
  } catch (error) {
    statusBadge.textContent = "Error";
    emailOutput.textContent = error.message;
  } finally {
    setLoading(false);
  }
});

copyButton.addEventListener("click", async () => {
  await navigator.clipboard.writeText(emailOutput.textContent);
  const previous = copyButton.textContent;
  copyButton.textContent = "Copied";
  window.setTimeout(() => {
    copyButton.textContent = previous;
  }, 1200);
});

function setLoading(isLoading) {
  button.disabled = isLoading;
  button.querySelector("span").textContent = isLoading ? "Generating..." : "Generate email";
  statusBadge.textContent = isLoading ? "Working" : statusBadge.textContent;
}
