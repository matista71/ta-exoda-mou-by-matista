let total = 0;

function addExpense() {
    const item = document.getElementById("item").value;
    const amount = parseFloat(document.getElementById("amount").value);

    if (!item || isNaN(amount)) {
        alert("Συμπλήρωσε περιγραφή και ποσό!");
        return;
    }

    const li = document.createElement("li");
    li.innerHTML = `${item} - ${amount.toFixed(2)} € <button onclick="removeExpense(this, ${amount})">X</button>`;
    document.getElementById("list").appendChild(li);

    total += amount;
    updateTotal();

    document.getElementById("item").value = "";
    document.getElementById("amount").value = "";
}

function removeExpense(button, amount) {
    button.parentElement.remove();
    total -= amount;
    updateTotal();
}

function updateTotal() {
    document.getElementById("total").innerText = total.toFixed(2);
}
