// Toggle advanced settings display
function toggleSettings() {
  const settings = document.getElementById("advancedSettings");
  const chevron = document.getElementById("chevron");
  settings.classList.toggle("hidden");
  settings.classList.toggle("flex");
  chevron.classList.toggle("rotate-180");
}

document
  .getElementById("downloadForm")
  .addEventListener("submit", async (e) => {
    e.preventDefault();

    const btn = document.getElementById("downloadBtn");
    const status = document.getElementById("statusMessage");

    // Collect data
    const url = document.getElementById("url").value;
    const format = document.querySelector('input[name="format"]:checked').value;
    const startTime = document.getElementById("start_time").value;
    const endTime = document.getElementById("end_time").value;
    const cookiesFile = document.getElementById("cookies_file").files[0];

    // Reset UI to loading state
    btn.disabled = true;
    btn.innerHTML = `<i class="ph ph-spinner animate-spin text-xl"></i> Processing...`;
    status.className = "mt-4 hidden";

    try {
      // Use FormData to send file and text data together
      const formData = new FormData();
      formData.append("url", url);
      formData.append("format", format);
      if (startTime) formData.append("start_time", startTime);
      if (endTime) formData.append("end_time", endTime);
      if (cookiesFile) formData.append("cookies_file", cookiesFile);

      // Send request
      const response = await fetch("/download", {
        method: "POST",
        body: formData,
      });

      if (!response.ok) {
        const err = await response.json();
        throw new Error(err.detail || "Download failed");
      }

      // Handle file download
      const blob = await response.blob();
      const downloadUrl = window.URL.createObjectURL(blob);
      const a = document.createElement("a");

      // Logic to get filename from header
      const contentDisposition = response.headers.get("Content-Disposition");
      let filename = `video.${format}`; // Default name

      if (contentDisposition) {
        const utf8Match = contentDisposition.match(
          /filename\*=utf-8''([^;]+)/i
        );
        if (utf8Match && utf8Match[1]) {
          filename = decodeURIComponent(utf8Match[1]);
        } else {
          const filenameMatch = contentDisposition.match(
            /filename="?([^";]+)"?/i
          );
          if (filenameMatch && filenameMatch[1]) {
            filename = filenameMatch[1];
          }
        }
      }

      // Trigger download
      a.href = downloadUrl;
      a.download = filename;
      document.body.appendChild(a);
      a.click();
      a.remove();
      window.URL.revokeObjectURL(downloadUrl);

      // Success notification
      status.textContent = "Download completed successfully!";
      status.className =
        "mt-4 block text-center text-sm p-3 rounded-lg bg-green-500/20 text-green-400 border border-green-500/30";
    } catch (error) {
      // Error notification
      console.error(error);
      status.textContent = `Error: ${error.message}`;
      status.className =
        "mt-4 block text-center text-sm p-3 rounded-lg bg-red-500/20 text-red-400 border border-red-500/30";
    } finally {
      // Reset button
      btn.disabled = false;
      btn.innerHTML = `<span>Download Now</span><i class="ph ph-download-simple text-xl"></i>`;
    }
  });
