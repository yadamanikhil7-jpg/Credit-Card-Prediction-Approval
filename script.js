const form = document.getElementById("predictionForm");
const resultEl = document.getElementById("result");
const predictBtn = document.getElementById("predictBtn");
const resetBtn = document.getElementById("resetBtn");

// Lightweight logistic regression-like model coefficients (example).
// These coefficients were chosen to provide a sensible client-side demo only.
const MODEL = {
    intercept: -1.2,
    coeffs: {
        age: 0.02,           // small positive effect per year
        income: 0.00002,     // per dollar
        creditScore: 0.008,  // per point
        loans: -0.5,         // negative effect per loan
        employed: 0.8,       // employed vs unemployed
        married: 0.25        // slight positive effect
    }
};

function logistic(z){
    return 1 / (1 + Math.exp(-z));
}

function validateInputs(values){
    const errors = [];
    if (!(values.age >= 18 && values.age <= 100)) errors.push('Age must be between 18 and 100');
    if (!(values.income >= 0)) errors.push('Income must be non-negative');
    if (!(values.creditScore >= 300 && values.creditScore <= 850)) errors.push('Credit score must be between 300 and 850');
    if (!(Number.isInteger(values.loans) && values.loans >= 0)) errors.push('Existing loans must be a whole number >= 0');
    return errors;
}

form.addEventListener('submit', function(event){
    event.preventDefault();

    // read inputs
    const values = {
        age: Number(document.getElementById('age').value),
        income: Number(document.getElementById('income').value),
        creditScore: Number(document.getElementById('creditScore').value),
        loans: Number(document.getElementById('loans').value),
        employment: document.getElementById('employment').value,
        married: document.getElementById('married').value
    };

    const errors = validateInputs(values);
    if(errors.length){
        resultEl.innerHTML = '⚠️ ' + errors.join('; ');
        resultEl.style.color = '#a65f00';
        return;
    }

    // call backend API for a real prediction
    predictBtn.disabled = true;
    predictBtn.textContent = 'Predicting...';

    fetch('http://localhost:5000/api/predict', {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify(values)
    })
    .then(r => r.json())
    .then(data => {
        if(data.error){
            resultEl.innerHTML = '⚠️ ' + data.error;
            resultEl.style.color = '#a65f00';
            return;
        }

        const prob = Math.round(data.probability * 100);
        const approved = data.approved;
        resultEl.style.color = approved ? 'green' : 'red';
        const emoji = approved ? '✅' : '❌';
        resultEl.innerHTML = `<div class="outcome">${emoji} ${approved ? 'Approved' : 'Rejected'} — Confidence: <strong>${prob}%</strong></div>`;
        if(data.contributions && data.contributions.length){
            const top = data.contributions.map(c => `${c.feature}: ${c.contribution.toFixed(2)}`);
            resultEl.innerHTML += `<div class="explain"><strong>Top factors:</strong> <span>${top.join(', ')}</span></div>`;
        }
    })
    .catch(err => {
        resultEl.innerHTML = '⚠️ Could not reach prediction server. Is it running?';
        resultEl.style.color = '#a65f00';
        console.error(err);
    })
    .finally(() => {
        predictBtn.disabled = false;
        predictBtn.textContent = 'Predict';
    });
});

resetBtn.addEventListener('click', function(){
    form.reset();
    resultEl.innerHTML = '';
    resultEl.style.color = '';
});

const scenarios = {
    good: {age: 45, income: 85000, creditScore: 780, loans: 1, employment: 'Employed', married: 'Yes'},
    avg: {age: 35, income: 55000, creditScore: 680, loans: 2, employment: 'Employed', married: 'No'},
    poor: {age: 28, income: 32000, creditScore: 580, loans: 3, employment: 'Self-Employed', married: 'No'}
};

function autoFill(scenario){
    document.getElementById('age').value = scenario.age;
    document.getElementById('income').value = scenario.income;
    document.getElementById('creditScore').value = scenario.creditScore;
    document.getElementById('loans').value = scenario.loans;
    document.getElementById('employment').value = scenario.employment;
    document.getElementById('married').value = scenario.married;
    resultEl.innerHTML = '';
    resultEl.style.color = '';
}

document.getElementById('goodCreditBtn').addEventListener('click', function(){
    autoFill(scenarios.good);
});

document.getElementById('avgCreditBtn').addEventListener('click', function(){
    autoFill(scenarios.avg);
});

document.getElementById('poorCreditBtn').addEventListener('click', function(){
    autoFill(scenarios.poor);
});