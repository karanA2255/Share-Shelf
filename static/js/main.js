/**
 * ShareShelf Interactive Client-side Script
 * Includes Trie live autocomplete, DSA calculator runner, and modal utilities.
 */

document.addEventListener('DOMContentLoaded', () => {
    // 1. Mobile Menu Toggle
    const mobileMenuBtn = document.getElementById('mobile-menu-btn');
    const mobileMenu = document.getElementById('mobile-menu');
    if (mobileMenuBtn && mobileMenu) {
        mobileMenuBtn.addEventListener('click', () => {
            mobileMenu.classList.toggle('hidden');
        });
    }

    // 2. Demo User Switcher Modal
    const demoModal = document.getElementById('demo-modal');
    const openDemoBtns = document.querySelectorAll('.open-demo-modal');
    const closeDemoBtns = document.querySelectorAll('.close-demo-modal');

    openDemoBtns.forEach(btn => {
        btn.addEventListener('click', (e) => {
            e.preventDefault();
            if (demoModal) demoModal.classList.remove('hidden');
        });
    });

    closeDemoBtns.forEach(btn => {
        btn.addEventListener('click', () => {
            if (demoModal) demoModal.classList.add('hidden');
        });
    });

    // Close on escape key
    document.addEventListener('keydown', (e) => {
        if (e.key === 'Escape' && demoModal && !demoModal.classList.contains('hidden')) {
            demoModal.classList.add('hidden');
        }
    });

    // 3. Trie Live Search Autocomplete
    const searchInputs = document.querySelectorAll('.trie-search-input');
    searchInputs.forEach(input => {
        const resultsContainer = document.querySelector(input.dataset.resultsTarget || '#search-autocomplete-results');
        if (!resultsContainer) return;

        let debounceTimer;
        input.addEventListener('input', (e) => {
            clearTimeout(debounceTimer);
            const query = e.target.value.trim();

            if (query.length < 2) {
                resultsContainer.innerHTML = '';
                resultsContainer.classList.add('hidden');
                return;
            }

            debounceTimer = setTimeout(() => {
                fetch(`/api/search?q=${encodeURIComponent(query)}`)
                    .then(res => res.json())
                    .then(items => {
                        if (!items || items.length === 0) {
                            resultsContainer.innerHTML = `
                                <div class="p-3 text-xs text-slate-500 text-center">
                                    No direct prefix match found in Trie. Press Enter to search all keywords.
                                </div>`;
                            resultsContainer.classList.remove('hidden');
                            return;
                        }

                        let html = '<div class="p-2 border-b border-slate-100 bg-slate-50 text-[11px] font-semibold text-slate-500 uppercase tracking-wider flex justify-between"><span>Trie Prefix Matches</span><span class="text-emerald-600 font-mono">O(L) Lookups</span></div>';
                        items.forEach(item => {
                            html += `
                                <a href="/resource/${item.id}" class="flex items-center gap-3 p-3 hover:bg-slate-50 transition border-b border-slate-100 last:border-b-0">
                                    <div class="w-8 h-8 rounded bg-emerald-100 text-emerald-700 flex items-center justify-center font-bold text-xs shrink-0">
                                        ${item.category ? item.category[0] : 'R'}
                                    </div>
                                    <div class="flex-1 min-w-0">
                                        <div class="font-medium text-sm text-slate-900 truncate">${item.title}</div>
                                        <div class="text-xs text-slate-500 flex items-center gap-2">
                                            <span>${item.category}</span>
                                            <span>•</span>
                                            <span>${item.city}</span>
                                            <span>•</span>
                                            <span class="text-emerald-600 font-medium">${item.quantity} ${item.unit || 'items'}</span>
                                        </div>
                                    </div>
                                </a>
                            `;
                        });
                        resultsContainer.innerHTML = html;
                        resultsContainer.classList.remove('hidden');
                    })
                    .catch(err => {
                        console.error("Autocomplete error:", err);
                    });
            }, 200);
        });

        // Hide autocomplete when clicking outside
        document.addEventListener('click', (e) => {
            if (!input.contains(e.target) && !resultsContainer.contains(e.target)) {
                resultsContainer.classList.add('hidden');
            }
        });
    });

    // 4. Interactive DSA Match Sandbox Calculator (on /dsa page)
    const dsaCalcBtn = document.getElementById('run-dsa-calc-btn');
    if (dsaCalcBtn) {
        dsaCalcBtn.addEventListener('click', () => {
            const resSelect = document.getElementById('calc-resource-select');
            const reqSelect = document.getElementById('calc-request-select');
            const outputBox = document.getElementById('calc-result-box');

            if (!resSelect || !reqSelect || !outputBox) return;

            const resId = resSelect.value;
            const reqId = reqSelect.value;

            outputBox.innerHTML = `
                <div class="p-8 text-center text-slate-500">
                    <div class="animate-spin inline-block w-6 h-6 border-2 border-emerald-600 border-t-transparent rounded-full mb-2"></div>
                    <div>Running multi-criteria matching algorithm...</div>
                </div>
            `;

            fetch('/api/match_calculator', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ resource_id: resId, request_id: reqId })
            })
            .then(res => res.json())
            .then(data => {
                if (data.error) {
                    outputBox.innerHTML = `<div class="p-4 text-red-600">${data.error}</div>`;
                    return;
                }

                const b = data.breakdown;
                outputBox.innerHTML = `
                    <div class="bg-white rounded-xl border border-slate-200 p-6 shadow-sm">
                        <div class="flex items-center justify-between pb-4 border-b border-slate-100">
                            <div>
                                <span class="text-xs uppercase tracking-wider font-semibold text-slate-400">Match Compatibility</span>
                                <h3 class="text-2xl font-black text-slate-900">${data.composite_score}%</h3>
                            </div>
                            <span class="px-3 py-1 text-xs font-bold rounded-full ${data.badge_color === 'green' ? 'bg-emerald-100 text-emerald-800' : (data.badge_color === 'blue' ? 'bg-blue-100 text-blue-800' : 'bg-amber-100 text-amber-800')}">
                                ${data.match_tier}
                            </span>
                        </div>

                        <p class="text-sm text-slate-600 my-4 bg-slate-50 p-3 rounded-lg border border-slate-100">
                            <strong>Algorithm Summary:</strong> ${data.summary}
                        </p>

                        <div class="space-y-3 mt-4 text-xs font-mono">
                            <div>
                                <div class="flex justify-between mb-1">
                                    <span class="text-slate-600">Category Match (Weight: 35%)</span>
                                    <span class="font-bold text-slate-900">${b.category.score}% → +${b.category.weighted} pts</span>
                                </div>
                                <div class="w-full bg-slate-100 h-2 rounded-full overflow-hidden">
                                    <div class="bg-emerald-500 h-full" style="width: ${b.category.score}%"></div>
                                </div>
                                <span class="text-[10px] text-slate-400">${b.category.status}</span>
                            </div>

                            <div>
                                <div class="flex justify-between mb-1">
                                    <span class="text-slate-600">Spatial Proximity via Haversine (Weight: 25%)</span>
                                    <span class="font-bold text-slate-900">${b.location.score}% → +${b.location.weighted} pts</span>
                                </div>
                                <div class="w-full bg-slate-100 h-2 rounded-full overflow-hidden">
                                    <div class="bg-blue-500 h-full" style="width: ${b.location.score}%"></div>
                                </div>
                                <span class="text-[10px] text-slate-400">Distance: ${b.location.distance_km} km</span>
                            </div>

                            <div>
                                <div class="flex justify-between mb-1">
                                    <span class="text-slate-600">Urgency Level (Weight: 20%)</span>
                                    <span class="font-bold text-slate-900">${b.urgency.score}% → +${b.urgency.weighted} pts</span>
                                </div>
                                <div class="w-full bg-slate-100 h-2 rounded-full overflow-hidden">
                                    <div class="bg-amber-500 h-full" style="width: ${b.urgency.score}%"></div>
                                </div>
                                <span class="text-[10px] text-slate-400">Urgency: ${b.urgency.level}</span>
                            </div>

                            <div>
                                <div class="flex justify-between mb-1">
                                    <span class="text-slate-600">Quantity Sufficiency (Weight: 20%)</span>
                                    <span class="font-bold text-slate-900">${b.quantity.score}% → +${b.quantity.weighted} pts</span>
                                </div>
                                <div class="w-full bg-slate-100 h-2 rounded-full overflow-hidden">
                                    <div class="bg-purple-500 h-full" style="width: ${b.quantity.score}%"></div>
                                </div>
                                <span class="text-[10px] text-slate-400">${b.quantity.status}</span>
                            </div>
                        </div>

                        <div class="mt-4 pt-3 border-t border-slate-100 text-[11px] text-slate-400 text-right">
                            Score formula: (0.35·S_cat) + (0.25·S_loc) + (0.20·S_urg) + (0.20·S_qty) = <strong>${data.composite_score}</strong>
                        </div>
                    </div>
                `;
            })
            .catch(err => {
                outputBox.innerHTML = `<div class="p-4 text-red-600">Calculation error: ${err.message}</div>`;
            });
        });
    }
});
