// NEIS API Configuration
const ATPT_OFCDC_SC_CODE = 'B10'; // 서울특별시교육청
const SD_SCHUL_CODE = '7010703'; // 자운고등학교
const API_URL = 'https://open.neis.go.kr/hub/mealServiceDietInfo';

// DOM Elements
const datePicker = document.getElementById('date-picker');
const prevBtn = document.getElementById('prev-btn');
const nextBtn = document.getElementById('next-btn');
const todayBtn = document.getElementById('today-btn');
const allergyInfoBtn = document.getElementById('allergy-info-btn');
const mealContainer = document.getElementById('meal-container');
const allergyModal = document.getElementById('allergy-modal');
const closeModalBtn = document.getElementById('close-modal-btn');
const modalOverlay = document.querySelector('.modal-overlay');

// State
let currentDate = new Date(); // 현재 앱에서 보고 있는 날짜
let bestDayOfMonth = null;
let fpInstance = null;

// Utilities
function formatDateInfo(date) {
    const year = date.getFullYear();
    const month = String(date.getMonth() + 1).padStart(2, '0');
    const day = String(date.getDate()).padStart(2, '0');
    const days = ['일', '월', '화', '수', '목', '금', '토'];
    const dayOfWeek = days[date.getDay()];
    
    return {
        formattedStr: `${year}${month}${day}`,
        displayStr: `${year}년 ${month}월 ${day}일 (${dayOfWeek})`
    };
}

function parseAllergies(dishName) {
    // 음식명과 알레르기 번호 분리 (예: "쌀밥(5.)", "김치찌개 1.2.3.")
    let cleanName = dishName.replace(/<br\/>/g, '');
    let allergies = [];
    
    // 알레르기 숫자 추출
    const allergyMatch = cleanName.match(/[\d\.]+/g);
    if (allergyMatch) {
        const lastMatch = allergyMatch[allergyMatch.length - 1]; // 보통 마지막에 위치함
        if (cleanName.endsWith(lastMatch) || cleanName.endsWith(lastMatch + ')') || cleanName.endsWith(lastMatch + '.)')) {
             allergies = lastMatch.split('.').filter(num => num.trim() !== '');
             // 이름에서 숫자와 괄호 등 제거
             cleanName = cleanName.replace(/[\d\.\(\)]+$/, '').trim();
        }
    }
    
    return { name: cleanName, allergies };
}

// Fetch Data
async function fetchMealData(dateStr) {
    try {
        const response = await fetch(`${API_URL}?Type=json&ATPT_OFCDC_SC_CODE=${ATPT_OFCDC_SC_CODE}&SD_SCHUL_CODE=${SD_SCHUL_CODE}&MLSV_YMD=${dateStr}`);
        const data = await response.json();
        
        if (data.mealServiceDietInfo) {
            return data.mealServiceDietInfo[1].row;
        } else {
            return null; // 급식 정보 없음
        }
    } catch (error) {
        console.error('API Fetch Error:', error);
        throw error;
    }
}

async function fetchMonthData(yyyy, mm) {
    try {
        const response = await fetch(`${API_URL}?Type=json&ATPT_OFCDC_SC_CODE=${ATPT_OFCDC_SC_CODE}&SD_SCHUL_CODE=${SD_SCHUL_CODE}&MLSV_YMD=${yyyy}${mm}`);
        const data = await response.json();
        
        if (data.mealServiceDietInfo) {
            return data.mealServiceDietInfo[1].row;
        }
        return [];
    } catch (error) {
        console.error('API Fetch Month Error:', error);
        return [];
    }
}

async function calculateBestDay(year, month) {
    const yyyy = year;
    const mm = String(month).padStart(2, '0');
    
    // 달이 바뀌면 이전에 계산된 최고 맛집 비우기
    bestDayOfMonth = null;
    if (fpInstance) fpInstance.redraw();
    
    const meals = await fetchMonthData(yyyy, mm);
    if (!meals || meals.length === 0) return;
    
    const scores = {};
    meals.forEach(meal => {
        const date = meal.MLSV_YMD; // "20260515"
        if (!scores[date]) scores[date] = 0;
        
        const dishes = meal.DDISH_NM.split('<br/>');
        dishes.forEach(dish => {
            const { name, allergies } = parseAllergies(dish);
            
            // 고기 알레르기 있으면 점수 추가
            if (allergies.includes('10') || allergies.includes('15') || allergies.includes('16')) {
                scores[date] += 2;
            }
            // 맛있는 키워드
            if (/돈까스|치킨|스파게티|피자|새우|케이크|아이스크림|마카롱|스테이크|함박|닭갈비|탕수육|갈비|마라팅|마라탕/.test(name)) {
                scores[date] += 3;
            }
        });
    });
    
    let bestDateStr = null;
    let maxScore = -1;
    for (const [date, score] of Object.entries(scores)) {
        if (score > maxScore) {
            maxScore = score;
            bestDateStr = date;
        }
    }
    
    if (bestDateStr && maxScore > 0) {
        const y = parseInt(bestDateStr.substring(0, 4));
        const m = parseInt(bestDateStr.substring(4, 6)) - 1;
        const d = parseInt(bestDateStr.substring(6, 8));
        bestDayOfMonth = new Date(y, m, d).getTime();
        
        if (fpInstance) fpInstance.redraw();
    }
}

// Render
function renderLoading() {
    mealContainer.innerHTML = `
        <div class="loading-state">
            <i class="ph ph-spinner-gap spinner"></i>
            <p>급식 정보를 불러오는 중입니다...</p>
        </div>
    `;
}

function renderError() {
    mealContainer.innerHTML = `
        <div class="empty-state">
            <i class="ph ph-warning-circle empty-icon"></i>
            <p>데이터를 불러오는 중 오류가 발생했습니다.<br>잠시 후 다시 시도해주세요.</p>
        </div>
    `;
}

function renderEmptyState(dateStr) {
    mealContainer.innerHTML = `
        <div class="empty-state">
            <i class="ph ph-tray empty-icon"></i>
            <p>${dateStr}은<br>급식 정보가 없습니다.</p>
        </div>
    `;
}

function renderMeals(meals) {
    mealContainer.innerHTML = ''; // 초기화
    
    meals.forEach(meal => {
        const mealType = meal.MMEAL_SC_NM; // 조식, 중식, 석식
        const calorie = meal.CAL_INFO;
        const dishes = meal.DDISH_NM.split('<br/>');
        
        const card = document.createElement('div');
        card.className = 'meal-card';
        
        let itemsHtml = '';
        dishes.forEach(dish => {
            if (!dish.trim()) return;
            
            const { name, allergies } = parseAllergies(dish);
            const isMeat = allergies.includes('10') || allergies.includes('15') || allergies.includes('16');
            const meatStar = isMeat ? `<i class="ph-fill ph-star meat-star" title="고기가 들어간 메뉴"></i>` : '';

            const allergiesHtml = allergies.length > 0 
                ? `<div class="meal-item-allergies">${allergies.map(a => `<span class="allergy-badge">${a}</span>`).join('')}</div>`
                : '';
                
            itemsHtml += `
                <div class="meal-item ${isMeat ? 'highlight-meat' : ''}">
                    <span class="meal-item-name">${name} ${meatStar}</span>
                    ${allergiesHtml}
                </div>
            `;
        });

        card.innerHTML = `
            <div class="meal-header">
                <div class="meal-title">
                    <i class="ph ${getMealIcon(mealType)}"></i>
                    ${mealType}
                </div>
                <div class="meal-calorie">${calorie}</div>
            </div>
            <div class="meal-items">${itemsHtml}</div>
        `;
        
        mealContainer.appendChild(card);
    });
}

function getMealIcon(type) {
    if (type.includes('조식')) return 'ph-sun-dim';
    if (type.includes('중식')) return 'ph-sun';
    if (type.includes('석식')) return 'ph-moon-stars';
    return 'ph-fork-knife';
}

// Controller
async function updateUI() {
    const dateInfo = formatDateInfo(currentDate);
    
    if (fpInstance) {
        fpInstance.setDate(currentDate, false);
    }
    
    // 오늘 날짜인지 확인하여 버튼 상태 변경
    const todayStr = formatDateInfo(new Date()).formattedStr;
    const isToday = dateInfo.formattedStr === todayStr;
    todayBtn.style.opacity = isToday ? '0.5' : '1';
    todayBtn.style.pointerEvents = isToday ? 'none' : 'auto';
    todayBtn.style.textDecoration = isToday ? 'none' : 'underline';
    
    renderLoading();
    
    try {
        const meals = await fetchMealData(dateInfo.formattedStr);
        if (meals && meals.length > 0) {
            renderMeals(meals);
        } else {
            renderEmptyState(dateInfo.displayStr);
        }
    } catch (error) {
        renderError();
    }
}

// Event Listeners
prevBtn.addEventListener('click', () => {
    currentDate.setDate(currentDate.getDate() - 1);
    updateUI();
});

nextBtn.addEventListener('click', () => {
    currentDate.setDate(currentDate.getDate() + 1);
    updateUI();
});

todayBtn.addEventListener('click', () => {
    currentDate = new Date();
    updateUI();
    // 달이 바뀌었는지 체크
    if (fpInstance && (fpInstance.currentMonth !== currentDate.getMonth() || fpInstance.currentYear !== currentDate.getFullYear())) {
        fpInstance.changeMonth(currentDate.getMonth(), false);
        fpInstance.changeYear(currentDate.getFullYear());
        calculateBestDay(currentDate.getFullYear(), currentDate.getMonth() + 1);
    }
});

allergyInfoBtn.addEventListener('click', () => {
    allergyModal.classList.add('active');
});

closeModalBtn.addEventListener('click', () => {
    allergyModal.classList.remove('active');
});

modalOverlay.addEventListener('click', () => {
    allergyModal.classList.remove('active');
});

// Init Flatpickr
fpInstance = flatpickr(datePicker, {
    locale: "ko",
    dateFormat: "Y-m-d",
    theme: "dark",
    disableMobile: "true",
    onChange: function(selectedDates) {
        if (selectedDates[0]) {
            currentDate = selectedDates[0];
            updateUI();
        }
    },
    onMonthChange: function(selectedDates, dateStr, instance) {
        calculateBestDay(instance.currentYear, instance.currentMonth + 1);
    },
    onYearChange: function(selectedDates, dateStr, instance) {
        calculateBestDay(instance.currentYear, instance.currentMonth + 1);
    },
    onDayCreate: function(dObj, dStr, fp, dayElem) {
        if (bestDayOfMonth && dayElem.dateObj.getTime() === bestDayOfMonth) {
            dayElem.classList.add('delicious-day');
            dayElem.title = "안티그래비티 픽! 이달의 맛집 ⭐";
        }
    }
});

// Calculate initial month's best day
calculateBestDay(currentDate.getFullYear(), currentDate.getMonth() + 1);

updateUI();
