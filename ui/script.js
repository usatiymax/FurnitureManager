document.getElementById('addBtn').addEventListener('click', sendToPython);

function sendToPython() {
    const material = {
        name: document.getElementById('matName').value,
        thickness: parseFloat(document.getElementById('matThick').value),
        grain: document.getElementById('matGrain').value
    };

    if (!material.name) {
        alert("Введите название материала");
        return;
    }

    const data = {
        action: 'save_material',
        payload: material
    };

    // Отправка во Fusion 360
    adsk.fusionSendData('save_material', JSON.stringify(data));
}

// Обработка данных от Python
window.fusionJavaScriptHandler = {
    handle: function(action, data) {
        if (action === 'update_list') {
            const materials = JSON.parse(data);
            const tbody = document.querySelector('#materialsTable tbody');
            tbody.innerHTML = '';
            
            materials.forEach(m => {
                const row = `
                    <tr>
                        <td><strong>${m.name}</strong></td>
                        <td>${m.thickness} мм</td>
                        <td>${formatGrain(m.grain)}</td>
                    </tr>`;
                tbody.innerHTML += row;
            });
        }
    }
};

function formatGrain(grain) {
    const dict = {
        'none': '—',
        'vertical': 'Вертикально',
        'horizontal': 'Горизонтально'
    };
    return dict[grain] || grain;
}

// Функция удаления (вызывается из HTML кнопки)
function deleteMaterial(index) {
    if (confirm("Удалить этот материал?")) {
        const data = {
            action: 'delete_material',
            payload: index
        };
        adsk.fusionSendData('delete_material', JSON.stringify(data));
    }
}

// Обновите функцию отрисовки таблицы, чтобы добавить кнопку удаления
window.fusionJavaScriptHandler = {
    handle: function(action, data) {
        if (action === 'update_list') {
            const materials = JSON.parse(data);
            const tbody = document.querySelector('#materialsTable tbody');
            tbody.innerHTML = '';
            
            materials.forEach((m, index) => {
                const row = `
                    <tr>
                        <td>${m.name}</td>
                        <td>${m.thickness}</td>
                        <td><button class="delete-btn" onclick="deleteMaterial(${index})">×</button></td>
                    </tr>`;
                tbody.innerHTML += row;
            });
        }
    }
};