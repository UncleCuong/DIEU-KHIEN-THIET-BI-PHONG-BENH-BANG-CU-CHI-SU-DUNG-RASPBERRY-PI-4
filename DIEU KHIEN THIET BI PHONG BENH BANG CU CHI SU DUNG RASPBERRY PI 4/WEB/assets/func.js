const client = mqtt.connect("ws://raspberrypi.local:9001");

const statusText = document.getElementById("status");
const messagesBox = document.getElementById("messages");

const topicMap = {
    'room/lamp1/control': document.getElementById("lamp1"),
    'room/lamp2/control': document.getElementById("lamp2"),
    'room/fan1/control': document.getElementById("fan1"),
    'room/fan2/control': document.getElementById("fan2")
};

let firstLoad = true;
let ignoreDuration = 500; // bỏ qua 500ms đầu sau khi kết nối

// --- LOAD HISTORY ---
let history = JSON.parse(localStorage.getItem("mqtt_history") || "[]");

// Render toàn bộ lịch sử
function renderHistory() {
    messagesBox.textContent = "";

    history.forEach(item => {
        messagesBox.textContent += `[${item.date} ${item.time}] ${item.topic}: ${item.msg}\n`;
    });

    messagesBox.scrollTop = messagesBox.scrollHeight;
}

renderHistory();

// --- CLEAR BUTTON ---
document.getElementById("btnClear").onclick = () => {
    history = [];
    localStorage.setItem("mqtt_history", JSON.stringify(history));
    messagesBox.textContent = "";
};

// --- MQTT ---
client.on("connect", () => {
    statusText.innerHTML = "Đã kết nối thành công với MQTT broker ✔";
    client.subscribe("#");

    // Sau 0.5 giây thì bắt đầu ghi history lại
    setTimeout(() => firstLoad = false, ignoreDuration);
});

client.on("message", (topic, payload) => {
    const msg = payload.toString();
    const now = new Date();
    const date = now.toLocaleDateString("vi-VN");   // dd/mm/yyyy
    const time = now.toLocaleTimeString("vi-VN");   // hh:mm:ss


    // Update UI
    if (topicMap[topic]) {
        topicMap[topic].textContent = msg;
    }

    // BỎ QUA message nếu đang trong giai đoạn load ban đầu
    if (firstLoad) return;

    // Save history
    const entry = { date, time, topic, msg };

    history.push(entry);

    if (history.length > 500) history.shift();

    localStorage.setItem("mqtt_history", JSON.stringify(history));
    renderHistory();
});

