const form = document.getElementById('plant-form');
const plantsBlock = document.getElementById('plants');
const statusBlock = document.getElementById('status');


async function loadPlants() {

    const response = await fetch('/api/plants');
    const plants = await response.json();

    renderPlants(plants);
}


form.addEventListener('submit', async (event) => {

    event.preventDefault();

    const name =
        document.getElementById('name').value.trim();

    const interval =
        Number(document.getElementById('interval').value);

    const response = await fetch('/api/plants', {
        method: 'POST',

        headers: {
            'Content-Type': 'application/json'
        },

        body: JSON.stringify({
            name,
            watering_interval_days: interval
        })
    });

    if (!response.ok) {
        statusBlock.textContent = 'Ошибка добавления растения';
        return;
    }

    form.reset();

    document.getElementById('interval').value = 7;

    statusBlock.textContent = 'Растение добавлено';

    await loadPlants();
});


async function waterPlant(id) {

    await fetch(`/api/plants/${id}/water`, {
        method: 'POST'
    });

    await loadPlants();
}


async function deletePlant(id) {

    await fetch(`/api/plants/${id}`, {
        method: 'DELETE'
    });

    await loadPlants();
}


function getState(nextWatering) {

    const today =
        new Date().toISOString().slice(0, 10);

    if (nextWatering < today) {
        return 'overdue';
    }

    if (nextWatering === today) {
        return 'today';
    }

    return 'future';
}


function renderPlants(plants) {

    if (plants.length === 0) {

        plantsBlock.innerHTML =
            '<p>Растения пока не добавлены.</p>';

        return;
    }

    plantsBlock.innerHTML = plants.map(plant => `

        <div class="plant ${getState(plant.next_watering)}">

            <h3>${escapeHtml(plant.name)}</h3>

            <p>
                Поливать каждые:
                ${plant.watering_interval_days} дн.
            </p>

            <p>
                Последний полив:
                ${plant.last_watered}
            </p>

            <p>
                Следующий полив:
                ${plant.next_watering}
            </p>

            <div class="actions">

                <button onclick="waterPlant(${plant.id})">
                    Полито
                </button>

                <button onclick="deletePlant(${plant.id})">
                    Удалить
                </button>

            </div>

        </div>

    `).join('');
}


function escapeHtml(value) {

    return String(value)
        .replaceAll('&', '&amp;')
        .replaceAll('<', '&lt;')
        .replaceAll('>', '&gt;')
        .replaceAll('"', '&quot;')
        .replaceAll("'", '&#039;');
}


loadPlants();
