document.addEventListener('DOMContentLoaded', () => {
    const menuButton = document.getElementById('menuButton');
    const sidebar = document.getElementById('sidebar');
    if (menuButton && sidebar) {
        menuButton.addEventListener('click', () => sidebar.classList.toggle('open'));
    }

    if (typeof Chart === 'undefined') return;

    Chart.defaults.font.family = 'Inter, Arial, sans-serif';
    Chart.defaults.color = '#687086';

    const common = {responsive: true, maintainAspectRatio: false};
    const revenueCanvas = document.getElementById('revenueChart');
    if (revenueCanvas) {
        new Chart(revenueCanvas, {
            type: 'line',
            data: {labels: ['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec'], datasets:[
                {label:'Revenue',data:[18,22,21,27,25,31,29,34,32,38,36,42],borderColor:'#4f46e5',backgroundColor:'rgba(79,70,229,.08)',fill:true,tension:.38,borderWidth:2,pointRadius:3},
                {label:'Previous year',data:[16,18,19,21,23,24,26,27,28,31,30,33],borderColor:'#c5cad5',borderDash:[5,5],tension:.38,borderWidth:1.5,pointRadius:0}
            ]},
            options:{...common,plugins:{legend:{position:'bottom'}},scales:{y:{beginAtZero:true,ticks:{callback:v=>'$'+v+'K'},grid:{color:'#edf0f5'}},x:{grid:{display:false}}}}
        });
    }

    const salesCanvas = document.getElementById('salesChart');
    if (salesCanvas) {
        new Chart(salesCanvas, {
            type: 'bar',
            data:{labels:['Mon','Tue','Wed','Thu','Fri','Sat','Sun'],datasets:[{label:'Sales',data:[42,55,48,68,61,82,74],backgroundColor:'#818cf8',borderRadius:5},{label:'Target',data:[50,50,55,60,65,70,75],type:'line',borderColor:'#f59e0b',tension:.3}]},
            options:{...common,plugins:{legend:{position:'bottom'}},scales:{y:{beginAtZero:true,grid:{color:'#edf0f5'}},x:{grid:{display:false}}}}
        });
    }

    const categoryCanvas = document.getElementById('categoryChart');
    if (categoryCanvas) {
        new Chart(categoryCanvas, {
            type:'doughnut',
            data:{labels:['Electronics','Clothing','Home','Beauty','Other'],datasets:[{data:[32,24,18,16,10],backgroundColor:['#4f46e5','#8b5cf6','#22c55e','#f59e0b','#94a3b8'],borderWidth:3,borderColor:'#fff'}]},
            options:{...common,cutout:'68%',plugins:{legend:{position:'bottom',labels:{boxWidth:10,padding:12}}}}
        });
    }

    const analyticsCanvas = document.getElementById('analyticsChart');
    if (analyticsCanvas) {
        new Chart(analyticsCanvas,{type:'bar',data:{labels:['Online','Retail','Marketplace','Social','Wholesale'],datasets:[{label:'Revenue (K)',data:[46,38,29,18,21],backgroundColor:['#4f46e5','#818cf8','#8b5cf6','#c4b5fd','#94a3b8'],borderRadius:6}]},options:{...common,plugins:{legend:{display:false}},scales:{y:{beginAtZero:true,grid:{color:'#edf0f5'}},x:{grid:{display:false}}}}});
    }

    const forecastCanvas = document.getElementById('forecastChart');
    if (forecastCanvas) {
        new Chart(forecastCanvas,{type:'line',data:{labels:['Week 1','Week 2','Week 3','Week 4','Week 5','Week 6'],datasets:[{label:'Actual',data:[62,68,71,76,null,null],borderColor:'#4f46e5',tension:.35},{label:'Demo forecast',data:[76,79,83,86,91,96],borderColor:'#8b5cf6',borderDash:[6,4],tension:.35}]},options:{...common,scales:{y:{beginAtZero:true,grid:{color:'#edf0f5'}},x:{grid:{display:false}}}}});
    }
});
