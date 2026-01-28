document.addEventListener('DOMContentLoaded', function() {
    const habitMatrix = document.getElementById('habit-matrix');
    const addHabitForm = document.getElementById('add-habit-form');
    const habitNameInput = document.getElementById('habit-name');

    async function fetchHabits() {
        try {
            const response = await fetch('/habits');
            const data = await response.json();
            renderHabitMatrix(data.habits, data.dates);
        } catch (error) {
            console.error('Error fetching habits:', error);
        }
    }

    const motivationalPhrases = [
        "Great job!",
        "Keep it up!",
        "You're on a roll!",
        "Success is a series of small wins.",
        "Every step counts.",
        "You're building a better you.",
        "Consistency is key!"
    ];

    function renderHabitMatrix(habits, dates) {
        let table = '<table class="table table-bordered">';
        
        // Header
        table += '<thead><tr><th>Habit</th>';
        dates.forEach(date => {
            table += `<th>${date.day}</th>`;
        });
        table += '<th>Delete</th></tr></thead>';

        // Body
        table += '<tbody>';
        habits.forEach(habit => {
            table += `<tr><td class="habit-name">${habit.name}</td>`;
            dates.forEach(date => {
                const completed = habit.completions.includes(date.date);
                table += `<td class="text-center"><input type="checkbox" class="completion-checkbox" data-habit-id="${habit.id}" data-date="${date.date}" ${completed ? 'checked' : ''}></td>`;
            });
            table += `<td><span class="delete-btn" data-habit-id="${habit.id}">❌</span></td>`;
            table += '</tr>';
        });
        table += '</tbody></table>';

        habitMatrix.innerHTML = table;
    }

    addHabitForm.addEventListener('submit', async function(event) {
        event.preventDefault();
        const habitName = habitNameInput.value.trim();
        if (habitName) {
            try {
                await fetch('/add_habit', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ name: habitName })
                });
                habitNameInput.value = '';
                fetchHabits();
            } catch (error) {
                console.error('Error adding habit:', error);
            }
        }
    });

    habitMatrix.addEventListener('change', async function(event) {
        const target = event.target;
        if (target.classList.contains('completion-checkbox')) {
            const habitId = target.dataset.habitId;
            const date = target.dataset.date;
            const isChecked = target.checked;

            try {
                await fetch('/complete_habit', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ habit_id: habitId, date: date })
                });

                if (isChecked) {
                    const randomPhrase = motivationalPhrases[Math.floor(Math.random() * motivationalPhrases.length)];
                    setTimeout(() => alert(randomPhrase), 100);
                }
                
                // We fetch habits again to ensure the UI is in sync with the backend state
                fetchHabits();

            } catch (error) {
                console.error('Error completing habit:', error);
            }
        }
    });

    habitMatrix.addEventListener('click', async function(event) {
        const target = event.target;
        if (target.classList.contains('delete-btn')) {
            const habitId = target.dataset.habitId;
            if (confirm('Are you sure you want to delete this habit?')) {
                try {
                    await fetch(`/delete_habit/${habitId}`, {
                        method: 'DELETE',
                    });
                    fetchHabits();
                } catch (error) {
                    console.error('Error deleting habit:', error);
                }
            }
        }
    });


    fetchHabits();
});
