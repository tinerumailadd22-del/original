
const wsStock = new WebSocket("ws://" + window.location.host + "/ws/stock/");
wsStock.onmessage = function(e) {
    const data = JSON.parse(e.data);
    document.getElementById("stock-" + data.product_id).textContent = data.new_stock;
};

const wsOrder = new WebSocket("ws://" + window.location.host + "/ws/order/");
wsOrder.onmessage = function(e) {
    const data = JSON.parse(e.data);
    document.getElementById("order-" + data.order_id).textContent = data.new_status;
};

const wsOnline = new WebSocket("ws://" + window.location.host + "/ws/online_users/");
wsOnline.onmessage = function(e) {
    const data = JSON.parse(e.data);
    document.getElementById("online_users").innerHTML = "";
    data.online_users.forEach(id => {
        const li = document.createElement("li");
        li.textContent = id;  // 必要に応じて username に変換
        document.getElementById("online_users").appendChild(li);
    });
};
