import { createFileRoute, Link } from '@tanstack/react-router';
import { useEffect, useState } from 'react';
import { getRecipes } from '../../../server-functions/recipes';
import { getViewHistory } from '../../../server-functions/history';
import {
  Search,
  ChevronRight,
  Coffee,
  Layers,
  Sun,
  Moon,
  Cookie,
  MapPin,
  Clock,
  Leaf,
  Utensils,
  History,
  SlidersHorizontal,
  X,
  Sparkles,
  RotateCcw,
} from 'lucide-react';

const AI_SEARCH_ENDPOINT = 'http://localhost:8000/api/recipe-search';

type MealType = 'ontbijt' | 'lunch' | 'middagmaaltijd' | 'avondeten' | 'dessert';
type ProteinFilter = 'all' | 'meat' | 'fish' | 'vegetarian';

interface RecipeFilterState {
  minCalories: string;
  maxCalories: string;
  protein: ProteinFilter;
  ingredients: string;
}

const INITIAL_FILTERS: RecipeFilterState = {
  minCalories: '',
  maxCalories: '',
  protein: 'all',
  ingredients: '',
};

export const Route = createFileRoute('/dashboard/recipes/')({
  loader: async () => {
    const response = await getRecipes({ data: { limit: 500, all: true } });

    let historyEntries: any[] = [];
    try {
      const rawHistory = await getViewHistory();
      const uniqueMap = new Map<string, any>();
      rawHistory.forEach((entry: any) => {
        const recipeId = entry.recipe?.id;
        if (!recipeId) return;
        const currentViewed = new Date(entry.viewedAt).getTime();
        const existing = uniqueMap.get(recipeId);
        if (!existing || currentViewed > new Date(existing.viewedAt).getTime()) {
          uniqueMap.set(recipeId, entry);
        }
      });
      historyEntries = Array.from(uniqueMap.values())
        .sort((a: any, b: any) => new Date(b.viewedAt).getTime() - new Date(a.viewedAt).getTime())
        .slice(0, 15);
    } catch {
      // gebruiker niet geautoriseerd of fout → lege geschiedenis
    }

    return {
      allRecipes: response.recipes || [],
      history: historyEntries,
    };
  },
  component: RecipesMainPage,
});

function RecipesMainPage() {
  const { allRecipes, history } = Route.useLoaderData() as {
    allRecipes: any[];
    history: any[];
  };

  const [searchQuery, setSearchQuery] = useState('');
  const [filters, setFilters] = useState<RecipeFilterState>(INITIAL_FILTERS);
  const [showFilters, setShowFilters] = useState(true);

  const [aiResults, setAiResults] = useState<any[] | null>(null);
  const [aiSummary, setAiSummary] = useState<string>('');
  const [isAiLoading, setIsAiLoading] = useState(false);
  const [aiError, setAiError] = useState<string | null>(null);

  const activeFilterCount = [
    filters.minCalories.trim() !== '',
    filters.maxCalories.trim() !== '',
    filters.protein !== 'all',
    filters.ingredients.trim() !== '',
  ].filter(Boolean).length;

  const hasActiveSearchOrFilter =
    searchQuery.trim().length > 0 || activeFilterCount > 0;

  // Lokale fallback / voorlopige filtering zolang de AI-API nog niet reageert
  const localFilteredRecipes = allRecipes.filter((r: any) => {
    const q = searchQuery.trim().toLowerCase();
    const matchesQuery =
      !q ||
      String(r.name || '').toLowerCase().includes(q) ||
      (r.nameNl && String(r.nameNl).toLowerCase().includes(q)) ||
      String(r.category || '').toLowerCase().includes(q);

    const cal = Number(r.calories);
    const minCal = filters.minCalories ? Number(filters.minCalories) : null;
    const maxCal = filters.maxCalories ? Number(filters.maxCalories) : null;
    const matchesMinCal = minCal === null || (!Number.isNaN(cal) && cal >= minCal);
    const matchesMaxCal = maxCal === null || (!Number.isNaN(cal) && cal <= maxCal);

    const searchableText = [
      r.name,
      r.nameNl,
      r.category,
      Array.isArray(r.ingredients) ? r.ingredients.join(' ') : r.ingredients,
    ]
      .filter(Boolean)
      .join(' ')
      .toLowerCase();

    const meatKeywords = ['kip', 'chicken', 'rund', 'beef', 'varken', 'pork', 'lam', 'lamb', 'gehakt', 'vlees', 'meat'];
    const fishKeywords = ['vis', 'fish', 'zalm', 'salmon', 'tilapia', 'bakkeljauw', 'garnaal', 'garnalen', 'shrimp', 'tonijn', 'tuna'];

    let matchesProtein = true;
    if (filters.protein === 'meat') {
      matchesProtein = meatKeywords.some((kw) => searchableText.includes(kw));
    } else if (filters.protein === 'fish') {
      matchesProtein = fishKeywords.some((kw) => searchableText.includes(kw));
    } else if (filters.protein === 'vegetarian') {
      matchesProtein =
        !meatKeywords.some((kw) => searchableText.includes(kw)) &&
        !fishKeywords.some((kw) => searchableText.includes(kw));
    }

    const ingredientTerms = filters.ingredients
      .split(',')
      .map((s) => s.trim().toLowerCase())
      .filter(Boolean);

    const matchesIngredients =
      ingredientTerms.length === 0 ||
      ingredientTerms.every((term) => searchableText.includes(term));

    return (
      matchesQuery &&
      matchesMinCal &&
      matchesMaxCal &&
      matchesProtein &&
      matchesIngredients
    );
  });

  // Verbinding met het Python/Ollama AI-gedeelte met kleine debounce
  useEffect(() => {
    if (!hasActiveSearchOrFilter) {
      setAiResults(null);
      setAiSummary('');
      setAiError(null);
      setIsAiLoading(false);
      return;
    }

    const controller = new AbortController();
    const timer = setTimeout(async () => {
      setIsAiLoading(true);
      setAiError(null);

      try {
        const payload = {
          query: searchQuery.trim(),
          filters: {
            minCalories: filters.minCalories ? Number(filters.minCalories) : null,
            maxCalories: filters.maxCalories ? Number(filters.maxCalories) : null,
            protein: filters.protein === 'all' ? null : filters.protein,
            ingredients: filters.ingredients
              .split(',')
              .map((s) => s.trim())
              .filter(Boolean),
          },
        };

        const response = await fetch(AI_SEARCH_ENDPOINT, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify(payload),
          signal: controller.signal,
        });

        if (!response.ok) {
          throw new Error(`AI API reageerde met status ${response.status}`);
        }

        const data = await response.json();

        // Ondersteunt zowel volledige recipe-objecten als een lijst van recipeIds
        let resolvedRecipes: any[] = [];
        if (Array.isArray(data.recipes)) {
          resolvedRecipes = data.recipes;
        } else if (Array.isArray(data.recipeIds)) {
          const idSet = new Set(data.recipeIds.map(String));
          resolvedRecipes = allRecipes.filter((r: any) => idSet.has(String(r.id)));
        } else if (Array.isArray(data)) {
          resolvedRecipes = data;
        }

        setAiResults(resolvedRecipes);
        setAiSummary(typeof data.summary === 'string' ? data.summary : '');
      } catch (err: any) {
        if (err?.name === 'AbortError') return;
        setAiResults(null);
        setAiSummary('');
        setAiError(
          'AI-zoekservice nog niet bereikbaar — lokale filterresultaten worden getoond.'
        );
      } finally {
        setIsAiLoading(false);
      }
    }, 350);

    return () => {
      clearTimeout(timer);
      controller.abort();
    };
  }, [searchQuery, filters, hasActiveSearchOrFilter, allRecipes]);

  const displayedRecipes = aiResults !== null ? aiResults : localFilteredRecipes;

  const handleResetAll = () => {
    setSearchQuery('');
    setFilters(INITIAL_FILTERS);
    setAiResults(null);
    setAiSummary('');
    setAiError(null);
  };

  const getByMealType = (type: string) => {
    const target = type.toLowerCase().trim();
    return allRecipes
      .filter((r: any) => {
        let cleanTypes: string[] = [];
        try {
          if (Array.isArray(r.mealTypes)) {
            cleanTypes = r.mealTypes;
          } else if (typeof r.mealTypes === 'string') {
            const parsed = JSON.parse(r.mealTypes);
            cleanTypes = Array.isArray(parsed) ? parsed : [String(parsed)];
          }
        } catch {
          cleanTypes = [String(r.mealTypes)];
        }
        const normalized = cleanTypes.map((t) => String(t).toLowerCase().trim());
        if (target === 'dessert') {
          return (
            normalized.includes('dessert') ||
            normalized.includes('snack') ||
            normalized.includes('snacks')
          );
        }
        return normalized.includes(target);
      })
      .slice(0, 15);
  };

  const rows: { id: MealType; title: string; icon: React.ReactNode; items: any[] }[] = [
    {
      id: 'ontbijt',
      title: 'Ontbijt',
      icon: <Coffee className="h-5 w-5 text-amber-500" />,
      items: getByMealType('ontbijt'),
    },
    {
      id: 'lunch',
      title: 'Lunch',
      icon: <Layers className="h-5 w-5 text-blue-500" />,
      items: getByMealType('lunch'),
    },
    {
      id: 'middagmaaltijd',
      title: 'Warme Middagmaaltijd',
      icon: <Sun className="h-5 w-5 text-orange-500" />,
      items: getByMealType('middagmaaltijd'),
    },
    {
      id: 'avondeten',
      title: 'Avondeten',
      icon: <Moon className="h-5 w-5 text-indigo-500" />,
      items: getByMealType('avondeten'),
    },
    {
      id: 'dessert',
      title: 'Snacks & Desserts',
      icon: <Cookie className="h-5 w-5 text-rose-500" />,
      items: getByMealType('dessert'),
    },
  ];

  return (
    <div className="relative p-6 max-w-7xl mx-auto space-y-8 mt-6 overflow-hidden bg-[var(--bg-color)] text-[var(--text-color)] transition-colors duration-300">
      {/* Decoratieve bladeren */}
      <Leaf className="absolute -top-10 -left-10 w-40 h-40 text-[var(--primary-color)]/10 rotate-12 pointer-events-none" />
      <Leaf className="absolute -bottom-8 -right-8 w-36 h-36 text-[var(--primary-color)]/10 -rotate-12 pointer-events-none" />
      <Leaf className="absolute top-1/4 right-1/4 w-24 h-24 text-[var(--primary-color)]/10 rotate-45 pointer-events-none" />

      {/* Header Banner */}
      <div className="bg-gradient-to-r from-[#1A756A] to-[#2D9C8F] p-8 rounded-3xl text-white shadow-sm flex flex-col md:flex-row justify-between items-center gap-6">
        <div className="space-y-1">
          <h1 className="text-3xl md:text-4xl font-black tracking-tight flex items-center gap-3">
            <Utensils className="h-8 w-8" />
            <span>Alle Recepten</span>
          </h1>
          <p className="text-white/80 text-sm md:text-base font-medium max-w-xl">
            Ontdek de rijke smaken van de gezonde Surinaamse keuken.
          </p>
        </div>
        <div className="bg-white/10 px-5 py-3 rounded-2xl border border-white/10 text-center shrink-0 min-w-[100px]">
          <span className="block text-3xl font-black leading-none">{allRecipes.length}</span>
          <span className="text-[10px] uppercase font-bold tracking-wider opacity-70 block mt-1">Recepten</span>
        </div>
      </div>

      {/* Zoekbalk + Geavanceerde Filters */}
      <div className="max-w-4xl mx-auto space-y-4">
        <div className="flex flex-col sm:flex-row gap-3">
          <div className="relative flex-1">
            <Search className="absolute left-4 top-1/2 -translate-y-1/2 text-gray-400 h-5 w-5" />
            <input
              type="text"
              placeholder="Zoek recepten (bijv. Pom, Roti, Moksi Alesi of beschrijf wat je zoekt...)"
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
              className="w-full pl-12 pr-10 py-4 bg-[var(--card-bg)] border border-[var(--border-color)] rounded-2xl shadow-sm text-sm focus:ring-2 focus:ring-[var(--primary-color)] focus:outline-none transition-all text-[var(--text-color)]"
            />
            {searchQuery && (
              <button
                type="button"
                onClick={() => setSearchQuery('')}
                aria-label="Zoekopdracht wissen"
                className="absolute right-3.5 top-1/2 -translate-y-1/2 text-gray-400 hover:text-[var(--text-color)] p-1"
              >
                <X className="h-4 w-4" />
              </button>
            )}
          </div>

          <button
            type="button"
            onClick={() => setShowFilters((prev) => !prev)}
            className="inline-flex items-center justify-center gap-2 px-5 py-4 rounded-2xl bg-[var(--card-bg)] border border-[var(--border-color)] hover:border-[var(--primary-color)] text-sm font-bold shadow-sm transition-all shrink-0"
          >
            <SlidersHorizontal className="h-4 w-4 text-[var(--primary-color)]" />
            <span>Filters</span>
            {activeFilterCount > 0 && (
              <span className="px-2 py-0.5 text-xs rounded-full bg-[var(--primary-color)] text-white">
                {activeFilterCount}
              </span>
            )}
          </button>

          {hasActiveSearchOrFilter && (
            <button
              type="button"
              onClick={handleResetAll}
              className="inline-flex items-center justify-center gap-1.5 px-4 py-4 rounded-2xl border border-[var(--border-color)] bg-[var(--card-bg)] hover:bg-gray-50 dark:hover:bg-slate-800 text-xs font-bold transition-all shrink-0"
            >
              <RotateCcw className="h-4 w-4" />
              <span>Reset</span>
            </button>
          )}
        </div>

        {showFilters && (
          <div className="p-5 rounded-2xl bg-[var(--card-bg)] border border-[var(--border-color)] shadow-sm space-y-5">
            <div className="grid grid-cols-1 md:grid-cols-3 gap-5">
              {/* Eiwit / Type */}
              <div className="space-y-2">
                <label className="block text-xs font-bold uppercase tracking-wider text-gray-500 dark:text-slate-400">
                  Vlees / Vis / Vegetarisch
                </label>
                <div className="grid grid-cols-2 gap-2">
                  {(
                    [
                      { id: 'all', label: 'Alles' },
                      { id: 'meat', label: 'Met vlees' },
                      { id: 'fish', label: 'Met vis' },
                      { id: 'vegetarian', label: 'Vegetarisch' },
                    ] as { id: ProteinFilter; label: string }[]
                  ).map((option) => {
                    const active = filters.protein === option.id;
                    return (
                      <button
                        key={option.id}
                        type="button"
                        onClick={() =>
                          setFilters((prev) => ({ ...prev, protein: option.id }))
                        }
                        className={`px-3 py-2 rounded-xl text-xs font-bold border transition-all text-left ${
                          active
                            ? 'bg-[var(--primary-color)] text-white border-[var(--primary-color)]'
                            : 'bg-transparent border-[var(--border-color)] hover:border-[var(--primary-color)]'
                        }`}
                      >
                        {option.label}
                      </button>
                    );
                  })}
                </div>
              </div>

              {/* Calorieën */}
              <div className="space-y-2">
                <label className="block text-xs font-bold uppercase tracking-wider text-gray-500 dark:text-slate-400">
                  Calorieën (kcal)
                </label>
                <div className="grid grid-cols-2 gap-2">
                  <div>
                    <span className="block text-[11px] text-gray-400 mb-1">Min. kcal</span>
                    <input
                      type="number"
                      min={0}
                      placeholder="bijv. 200"
                      value={filters.minCalories}
                      onChange={(e) =>
                        setFilters((prev) => ({ ...prev, minCalories: e.target.value }))
                      }
                      className="w-full px-3 py-2 rounded-xl bg-[var(--bg-color)] border border-[var(--border-color)] text-xs focus:ring-2 focus:ring-[var(--primary-color)] focus:outline-none"
                    />
                  </div>
                  <div>
                    <span className="block text-[11px] text-gray-400 mb-1">Max. kcal</span>
                    <input
                      type="number"
                      min={0}
                      placeholder="bijv. 600"
                      value={filters.maxCalories}
                      onChange={(e) =>
                        setFilters((prev) => ({ ...prev, maxCalories: e.target.value }))
                      }
                      className="w-full px-3 py-2 rounded-xl bg-[var(--bg-color)] border border-[var(--border-color)] text-xs focus:ring-2 focus:ring-[var(--primary-color)] focus:outline-none"
                    />
                  </div>
                </div>
              </div>

              {/* Ingrediënten */}
              <div className="space-y-2">
                <label
                  htmlFor="ingredient-filter"
                  className="block text-xs font-bold uppercase tracking-wider text-gray-500 dark:text-slate-400"
                >
                  Ingrediënten
                </label>
                <input
                  id="ingredient-filter"
                  type="text"
                  placeholder="bijv. kip, bakkeljauw, kousenband"
                  value={filters.ingredients}
                  onChange={(e) =>
                    setFilters((prev) => ({ ...prev, ingredients: e.target.value }))
                  }
                  className="w-full px-3 py-2 rounded-xl bg-[var(--bg-color)] border border-[var(--border-color)] text-xs focus:ring-2 focus:ring-[var(--primary-color)] focus:outline-none"
                />
                <p className="text-[11px] text-gray-400">
                  Meerdere ingrediënten scheiden met een komma.
                </p>
              </div>
            </div>
          </div>
        )}
      </div>

      {/* Gefilterde resultaten of standaard categorie-overzicht */}
      {hasActiveSearchOrFilter ? (
        <div className="space-y-4">
          <div className="flex flex-wrap items-center justify-between gap-2">
            <h2 className="text-2xl font-bold flex items-center gap-2">
              <Sparkles className="h-5 w-5 text-[var(--primary-color)]" />
              <span>Resultaten ({displayedRecipes.length})</span>
            </h2>
            {isAiLoading && (
              <span className="text-xs font-semibold text-[var(--primary-color)]">
                AI-filter wordt verwerkt...
              </span>
            )}
          </div>

          {aiSummary && (
            <div className="p-4 rounded-2xl bg-teal-50/60 dark:bg-teal-950/20 border border-teal-200/60 dark:border-teal-800/40 text-xs md:text-sm">
              {aiSummary}
            </div>
          )}

          {aiError && (
            <div className="p-3 rounded-xl bg-amber-50 dark:bg-amber-950/30 border border-amber-200 dark:border-amber-800/40 text-amber-800 dark:text-amber-200 text-xs">
              {aiError}
            </div>
          )}

          {displayedRecipes.length === 0 ? (
            <div className="p-8 text-center bg-[var(--card-bg)] border border-dashed border-[var(--border-color)] rounded-2xl text-gray-400 text-sm space-y-3">
              <p>Geen recepten gevonden voor deze zoekopdracht of filters.</p>
              <button
                type="button"
                onClick={handleResetAll}
                className="inline-flex items-center gap-1.5 px-4 py-2 rounded-xl bg-[var(--primary-color)] text-white text-xs font-bold"
              >
                Filters wissen
              </button>
            </div>
          ) : (
            <div className="grid grid-cols-1 sm:grid-cols-2 md:grid-cols-4 gap-6">
              {displayedRecipes.map((recipe: any) => (
                <RecipeCard key={recipe.id} recipe={recipe} />
              ))}
            </div>
          )}
        </div>
      ) : (
        <>
          {rows.map(
            (row) =>
              row.items.length > 0 && (
                <div key={row.id} className="space-y-4">
                  <div className="flex justify-between items-end border-b border-[var(--border-color)] pb-2">
                    <div className="flex items-center gap-2">
                      {row.icon}
                      <h2 className="text-xl font-bold">{row.title}</h2>
                    </div>
                    <Link
                      to="/dashboard/recipes/$category"
                      params={{ category: row.id }}
                      className="inline-flex items-center gap-1 text-xs font-bold px-4 py-2 rounded-lg bg-[var(--primary-color)] text-white hover:bg-[var(--secondary-color)] transition-colors no-underline"
                    >
                      Bekijk alles <ChevronRight className="h-4 w-4" />
                    </Link>
                  </div>
                  <div className="flex gap-6 overflow-x-auto pb-4 snap-x scrollbar-none">
                    {row.items.map((recipe: any) => (
                      <div key={recipe.id} className="min-w-[240px] md:min-w-[265px] max-w-[280px]">
                        <RecipeCard recipe={recipe} />
                      </div>
                    ))}
                  </div>
                </div>
              )
          )}

          {/* Onlangs Bekeken (zonder dubbele recepten) */}
          {history.length > 0 && (
            <div className="space-y-4">
              <div className="flex items-center gap-2 border-b border-[var(--border-color)] pb-2">
                <History className="h-5 w-5 text-[var(--primary-color)]" />
                <h2 className="text-xl font-bold">Onlangs Bekeken</h2>
              </div>
              <div className="flex gap-6 overflow-x-auto pb-4 snap-x scrollbar-none">
                {history.map((entry: any) => (
                  <div key={entry.historyId} className="min-w-[240px] md:min-w-[265px] max-w-[280px]">
                    <RecipeCard recipe={entry.recipe} />
                  </div>
                ))}
              </div>
            </div>
          )}
        </>
      )}
    </div>
  );
}

function RecipeCard({ recipe }: { recipe: any }) {
  return (
    <Link
      to="/dashboard/recipes/view/$recipeId"
      params={{ recipeId: recipe.id }}
      className="bg-[var(--card-bg)] border border-[var(--border-color)] rounded-2xl shadow-sm overflow-hidden snap-start hover:shadow-md transition-all no-underline text-current flex flex-col justify-between group"
    >
      <div className="relative h-40 w-full bg-gray-50 dark:bg-slate-800 overflow-hidden">
        <img
          src={recipe.imageUrl}
          alt={recipe.name}
          className="w-full h-full object-cover group-hover:scale-105 transition-transform duration-500"
        />
      </div>
      <div className="p-4 space-y-3 flex-1 flex flex-col justify-between">
        <div className="space-y-1">
          <span className="inline-block text-[10px] font-bold text-[var(--primary-color)] uppercase bg-teal-50 dark:bg-teal-950/30 px-2 py-0.5 rounded tracking-wider border border-teal-100 dark:border-teal-800/40">
            {recipe.category}
          </span>
          <h3 className="font-bold text-sm leading-snug line-clamp-2 text-[var(--text-color)]">
            {recipe.name}
          </h3>
        </div>
        <div className="flex items-center justify-between text-[11px] text-gray-500 dark:text-slate-400 pt-2 border-t border-gray-50 dark:border-slate-800/40">
          <span className="flex items-center gap-1 font-semibold">
            <MapPin className="h-3 w-3" />
            <span>{recipe.area || 'Algemeen'}</span>
          </span>
          <span className="flex items-center gap-1 font-semibold">
            <Clock className="h-3 w-3" />
            <span>{recipe.calories ? `${recipe.calories} kcal` : '~30 min'}</span>
          </span>
        </div>
      </div>
    </Link>
  );
}