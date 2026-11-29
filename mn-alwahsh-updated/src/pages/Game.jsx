import { useState, useCallback, useEffect, useRef } from 'react';
import { createPortal } from 'react-dom';
import { ZoomIn, ZoomOut } from 'lucide-react';

import { AnimatePresence } from 'framer-motion';
import { generateQuestion, resetQuestionCache, prefetchWikipedia, pregenerateAllTiles } from '../utils/questionGenerator';
import { insertGameSession, updateGameSession } from '../utils/supabaseClient';
import { saveSession, loadSession, clearSession } from '../utils/sessionStore';
import { sounds } from '../utils/soundEffects';
import SetupScreen from '../components/game/SetupScreen';
import ScoreBar from '../components/game/ScoreBar';
import GameBoard from '../components/game/GameBoard';
import QuestionModal, { LOCKED_VIEWPORT } from '../components/game/QuestionModal';
import WinnerScreen from '../components/game/WinnerScreen';
import SpecialCards from '../components/game/SpecialCards';
import GameNameScreen from '../components/game/GameNameScreen';
import LuckyDoublePopup from '../components/game/LuckyDoublePopup';
import FirstTimeTips, { BOARD_TIPS } from '../components/game/FirstTimeTips';
import { friendSuggestion } from '../utils/soloEngine';
import {
  POINT_VALUES, BONUS_CONF, pickGiftTiles, pickTrapTiles, pickGoldenTile, goldenAvailable,
  canTrailingTeamStillWin, GOLDEN_UNLOCK_SCORE, GOLDEN_REWARD, GOLDEN_STEAL_REWARD,
} from '../utils/multiplayerRules';
import GiftBoxScreen from '../components/game/GiftBoxScreen';

const TOTAL_TILES = 36;

export default function Game() {
  const [gameName, setGameName] = useState(null);

  const [gamePhase, setGamePhase] = useState('setup');
  const [categories, setCategories] = useState([]);
  const [teams, setTeams] = useState({ 1: { name: '', score: 0, scoreKey: 0 }, 2: { name: '', score: 0, scoreKey: 0 } });
  const [currentTeam, setCurrentTeam] = useState(1);
  const [answeredTiles, setAnsweredTiles] = useState(new Set());
  const [teamLifelines, setTeamLifelines] = useState({ 1: {}, 2: {} });
  const [readyTiles, setReadyTiles] = useState(new Set());

  // Question modal state
  const [modalOpen, setModalOpen] = useState(false);
  const [modalPhase, setModalPhase] = useState('lifeline-before');
  const [currentTile, setCurrentTile] = useState(null);
  const [currentQuestion, setCurrentQuestion] = useState(null);
  // Net score change from the current question's resolution — {1: n, 2: n}.
  // Recorded in handleAnswer so a report-after-answering can reverse the
  // exact effect (correct-answer points, trap/bonus penalties, steal
  // swings — whatever combination applied) without re-deriving it.
  const lastAnswerDeltaRef = useRef({ 1: 0, 2: 0 });
  const [loading, setLoading] = useState(false);
  const [answered, setAnswered] = useState(false);
  const [selectedAnswer, setSelectedAnswer] = useState(null);
  const [isCorrect, setIsCorrect] = useState(false);
  const [activeLifeline, setActiveLifeline] = useState(null);
  const [trapActiveForTile, setTrapActiveForTile] = useState(false); // "دبل يا كبير" stays active even if another help button is used after it
  // 🗑️ "احذف اجابة": every answer scratched so far (gifts let a team scratch more than one)
  const [removedAnswers, setRemovedAnswers] = useState([]);
  // 📞 "اتصل بصديق": the option the friend suggests (right 70% of the time — same as solo)
  const [friendKey, setFriendKey] = useState(null);
  const [restTarget, setRestTarget] = useState(null);
  const [twoAnswersMode, setTwoAnswersMode] = useState(false);
  // Every wrong pick on this question, so all of them stay red (a two-answers
  // miss, or a miss followed by the other team's steal)
  const [wrongAnswers, setWrongAnswers] = useState([]);
  const [timerSeconds, setTimerSeconds] = useState(null);
  const [stealMode, setStealMode] = useState(false);
  const [usedLucky, setUsedLucky] = useState({ 1: false, 2: false });
  const [usedQuickTimer, setUsedQuickTimer] = useState({ 1: false, 2: false });
  const [usedPassToOther, setUsedPassToOther] = useState({ 1: false, 2: false });
  const [quickTimerActiveFor, setQuickTimerActiveFor] = useState(null);
  const timerRef = useRef(null);
  const usedAnswersRef = useRef({});
  const gameSessionIdRef = useRef(null);

  // Lucky Double state
  const [luckyCell, setLuckyCell] = useState(() => {
    try { const s = sessionStorage.getItem('luckyCell'); return s ? JSON.parse(s) : null; } catch { return null; }
  });
  const [luckyDoubleActive, setLuckyDoubleActive] = useState(false); // true when current tile is lucky for losing team
  const [showLuckyPopup, setShowLuckyPopup] = useState(false);
  const [luckyUsed, setLuckyUsed] = useState(false);

  // Bonus tiles: { "col-row": pointsTier } — must be declared before useEffects that reference it
  const [bonusTiles, setBonusTiles] = useState({});

  // Trap tiles: { "col-row": points } — one per tier (200 / 400 / 600). A wrong
  // answer costs the picking team the tile's points.
  const [trapTiles, setTrapTiles] = useState({});

  // Golden question: one 600-tier tile ("col-row"). It opens only for the team
  // that reaches 4000 points first (goldenOwner), or for both once it is the
  // last question on its side of the board.
  const [goldenTile, setGoldenTile] = useState(null);
  const [goldenOwner, setGoldenOwner] = useState(null);

  // Gift tiles: { "col-row": gift } — the team that answers one correctly gets
  // the gift (points, or an extra 📞 / 🗑️ help). giftHelps holds the extra
  // help uses a team has earned: { 1: { friend: n, callFriend: n }, 2: {...} }.
  const [giftTiles, setGiftTiles] = useState({});
  const [giftHelps, setGiftHelps] = useState({ 1: {}, 2: {} });
  // Surprise box shown after a correct answer on a tile that really holds a gift:
  // { team, gift } pending the team's choice, then { team, gift, opened } once decided.
  const [giftOffer, setGiftOffer] = useState(null);
  const [giftResult, setGiftResult] = useState(null); // opened gift for the question on screen
  const [giftEmpty, setGiftEmpty] = useState(false);  // marked tile, but nothing inside
  const lastGiftRef = useRef(null);

  // What the team had before this tile was opened. Closing a question without
  // answering puts all of it back — a help clicked then closed (maybe by
  // mistake) must not stay spent.
  const tileSnapshotRef = useRef(null);

  const startTimer = useCallback((seconds) => {
    setTimerSeconds(seconds);
    clearInterval(timerRef.current);
    timerRef.current = setInterval(() => {
      setTimerSeconds(prev => {
        if (prev <= 1) {
          clearInterval(timerRef.current);
          return 0;
        }
        return prev - 1;
      });
    }, 1000);
  }, []);

  const stopTimer = useCallback(() => {
    clearInterval(timerRef.current);
    pendingTimerRef.current = null;
    setTimerSeconds(null);
  }, []);

  // Song questions: hold the countdown until the clip actually starts playing
  // (after any YouTube ad). SongPlayer calls handleSongStarted.
  const pendingTimerRef = useRef(null);
  // The team gave the question away before seeing it (🎯 اسرق يا غالي) — the
  // other team answers it on a 10-second steal clock.
  const passPendingRef = useRef(false);
  const beginQuestionTimer = useCallback((q, seconds) => {
    if (q && q.itunes_id) {
      clearInterval(timerRef.current);
      pendingTimerRef.current = seconds;
      setTimerSeconds(null);
    } else {
      pendingTimerRef.current = null;
      startTimer(seconds);
    }
  }, [startTimer]);
  const handleSongStarted = useCallback(() => {
    const secs = pendingTimerRef.current;
    if (secs != null) {
      pendingTimerRef.current = null;
      startTimer(secs);
    }
  }, [startTimer]);



  // When timer hits 0 in normal mode, switch to steal mode
  useEffect(() => {
    if (timerSeconds === 0 && !stealMode && modalOpen && !answered) {
      setStealMode(true);
      startTimer(10);
    }
  }, [timerSeconds, stealMode, modalOpen, answered, startTimer]);

  // When steal timer hits 0, auto-close
  useEffect(() => {
    if (timerSeconds === 0 && stealMode && modalOpen && !answered) {
      stopTimer();
      setTimeout(() => {
        setCurrentTile(prev => {
          if (prev) {
            const tileKey = `${prev.colIndex}-${prev.rowIndex}`;
            setAnsweredTiles(p => new Set([...p, tileKey]));
          }
          return prev;
        });
        setCurrentTeam(p => (p === 1 ? 2 : 1));
        setModalOpen(false);
        setStealMode(false);
      }, 800);
    }
  }, [timerSeconds, stealMode, modalOpen, answered, stopTimer]);

  // Activate lucky double once 5 or fewer cells remain. Re-runs (via the deps
  // below) whenever luckyCell is cleared — including by the "waste" effect
  // right after this one — so a fresh cell gets picked from what's left
  // instead of the feature going permanently dark for the rest of the board.
  useEffect(() => {
    if (luckyUsed || luckyCell || gamePhase !== 'playing') return;
    const remaining = TOTAL_TILES - answeredTiles.size;
    if (remaining > 5 || remaining < 1) return;
    // Identify losing team
    const t1 = teams[1].score, t2 = teams[2].score;
    if (t1 === t2) return; // tied — no lucky double
    const losingTeamNum = t1 < t2 ? 1 : 2;
    // Find unanswered cells
    const unanswered = [];
    for (let col = 0; col < categories.length; col++) {
      for (let row = 0; row < 6; row++) {
        const key = `${col}-${row}`;
        if (!answeredTiles.has(key)) unanswered.push({ col, row });
      }
    }
    if (!unanswered.length) return;
    const picked = unanswered[Math.floor(Math.random() * unanswered.length)];
    const cell = { col: picked.col, row: picked.row, losingTeam: losingTeamNum };
    setLuckyCell(cell);
    try { sessionStorage.setItem('luckyCell', JSON.stringify(cell)); } catch {}
    console.log('[LuckyDouble] Assigned lucky cell:', cell);
  }, [answeredTiles.size, gamePhase, luckyCell, luckyUsed, teams, categories]);

  // If the assigned lucky cell gets answered without ever converting into a
  // lucky score (picked by the wrong team, or the losing team gets it wrong
  // and the steal doesn't count), clear it so the effect above can assign a
  // new one from the tiles still left — otherwise the losing team's one shot
  // at doubling points silently disappears for the rest of the game.
  useEffect(() => {
    if (!luckyCell || luckyUsed) return;
    const key = `${luckyCell.col}-${luckyCell.row}`;
    if (answeredTiles.has(key)) {
      setLuckyCell(null);
      try { sessionStorage.removeItem('luckyCell'); } catch {}
    }
  }, [answeredTiles, luckyCell, luckyUsed]);

  // Early game-end: the trailing team can no longer catch up, whatever happens
  // on the tiles still left (trap swing, bonus multipliers, gifts, luck cards,
  // "double", lucky double — see canTrailingTeamStillWin). Never evaluated
  // while a question is open: a score changing mid-question (e.g. a trap
  // penalty) must not cut the question and its result short.
  useEffect(() => {
    if (gamePhase !== 'playing' || categories.length === 0 || modalOpen || showLuckyPopup) return;
    const canWin = canTrailingTeamStillWin({
      scores: { 1: teams[1].score, 2: teams[2].score },
      numCategories: categories.length,
      answeredTiles,
      trapTiles,
      goldenTile,
      bonusTiles,
      giftTiles,
      teamLifelines,
      usedLucky,
      luckyUsed,
      luckyCell,
    });
    if (!canWin) setGamePhase('finished');
  }, [teams, answeredTiles, usedLucky, luckyCell, luckyUsed, gamePhase, categories, modalOpen, showLuckyPopup, trapTiles, goldenTile, bonusTiles, giftTiles, teamLifelines]);

  // The first team to reach 4000 points owns the golden question.
  useEffect(() => {
    if (gamePhase !== 'playing' || goldenOwner || !goldenTile) return;
    const a = teams[1].score >= GOLDEN_UNLOCK_SCORE;
    const b = teams[2].score >= GOLDEN_UNLOCK_SCORE;
    if (a || b) setGoldenOwner(a && b ? (teams[1].score >= teams[2].score ? 1 : 2) : a ? 1 : 2);
  }, [teams, gamePhase, goldenOwner, goldenTile]);

  // Persist game state on meaningful changes
  useEffect(() => {
    if (!gameName || gamePhase !== 'playing') return;
    saveSession(gameName, {
      gamePhase,
      categories,
      teams,
      currentTeam,
      answeredTiles: Array.from(answeredTiles),
      teamLifelines,
      usedLucky,
      usedQuickTimer,
      bonusTiles,
      trapTiles,
      goldenTile,
      goldenOwner,
      giftTiles,
      giftHelps,
    });
  }, [gameName, gamePhase, categories, teams, currentTeam, answeredTiles, teamLifelines, usedLucky, usedQuickTimer, bonusTiles, trapTiles, goldenTile, goldenOwner, giftTiles, giftHelps]);

  // Clear saved session when game is finished (game over — no resume needed)
  useEffect(() => {
    if (gamePhase === 'finished' && gameName) {
      clearSession(gameName);
      const t1 = teams[1]?.score ?? 0;
      const t2 = teams[2]?.score ?? 0;
      let winner = null;
      if (t1 > t2) winner = teams[1]?.name;
      else if (t2 > t1) winner = teams[2]?.name;
      else winner = 'تعادل';
      updateGameSession(gameSessionIdRef.current, {
        status: 'finished',
        winner,
        team1_score: t1,
        team2_score: t2,
      });
    }
  }, [gamePhase, gameName, teams]);

  // Pre-generate all questions silently in background
  const startPregeneration = useCallback((allCategories) => {
    setReadyTiles(new Set());
    prefetchWikipedia(allCategories).then(() => {
      pregenerateAllTiles(allCategories, POINT_VALUES, (cat, pts) => {
        const colIdx = allCategories.indexOf(cat);
        const ptIdx = POINT_VALUES.indexOf(pts);
        if (colIdx !== -1 && ptIdx !== -1) {
          // Each point value covers 2 display rows: ptIdx*2 and ptIdx*2+1
          setReadyTiles(prev => new Set([
            ...prev,
            `${colIdx}-${ptIdx * 2}`,
            `${colIdx}-${ptIdx * 2 + 1}`,
          ]));
        }
      });
    });
  }, []);

  const generateBonusTiles = useCallback((numCategories) => {
    const result = {};
    [[0,1,200],[2,3,400],[4,5,600]].forEach(([rowA, rowB, pts]) => {
      const pool = [];
      for (let col = 0; col < numCategories; col++) {
        pool.push(`${col}-${rowA}`, `${col}-${rowB}`);
      }
      for (let i = pool.length - 1; i > 0; i--) {
        const j = Math.floor(Math.random() * (i + 1));
        [pool[i], pool[j]] = [pool[j], pool[i]];
      }
      pool.slice(0, 2).forEach(k => { result[k] = pts; });
    });
    return result;
  }, []);

  // Traps (one per tier), the golden tile and the gift tiles — none of them
  // shares a tile with a bonus or with each other.
  const applySpecialTiles = useCallback((numCategories, bonusTilesVal) => {
    const traps = pickTrapTiles(numCategories, bonusTilesVal);
    const golden = pickGoldenTile(numCategories, { ...bonusTilesVal, ...traps });
    const excluded = { ...bonusTilesVal, ...traps };
    if (golden) excluded[golden] = true;
    setTrapTiles(traps);
    setGoldenTile(golden);
    setGoldenOwner(null);
    setGiftTiles(pickGiftTiles(numCategories, excluded));
    setGiftHelps({ 1: {}, 2: {} });
    setGiftOffer(null);
    setGiftResult(null);
  }, []);

  const handleStartGame = useCallback((setup) => {
    const allCategories = [...setup.team1.categories, ...setup.team2.categories];
    setCategories(allCategories);
    setTeams({
      1: { name: setup.team1.name, score: 0, scoreKey: 0 },
      2: { name: setup.team2.name, score: 0, scoreKey: 0 },
    });
    setCurrentTeam(1);
    setAnsweredTiles(new Set());
    setTeamLifelines({ 1: {}, 2: {} });
    setUsedLucky({ 1: false, 2: false });
    setUsedQuickTimer({ 1: false, 2: false });
    setQuickTimerActiveFor(null);
    usedAnswersRef.current = {};
    const bonusTilesVal = generateBonusTiles(allCategories.length);
    setBonusTiles(bonusTilesVal);
    applySpecialTiles(allCategories.length, bonusTilesVal);
    setGamePhase('playing');
    startPregeneration(allCategories);
    insertGameSession({
      game_name: gameName || null,
      team1_name: setup.team1.name,
      team2_name: setup.team2.name,
      categories: allCategories,
    }).then(id => { gameSessionIdRef.current = id; });
  }, [startPregeneration, generateBonusTiles, applySpecialTiles, gameName]);

  const getQuestion = useCallback(async (category, points) => {
    const prevAnswers = usedAnswersRef.current[category] || [];
    const res = await generateQuestion(category, points, prevAnswers);
    if (res?.correct && res?.options?.[res.correct]) {
      usedAnswersRef.current[category] = [
        ...(usedAnswersRef.current[category] || []),
        res.options[res.correct],
      ];
    }
    return res;
  }, []);

  const handleTileClick = useCallback((colIndex, rowIndex, category, points) => {
    sounds.tileClick();
    // Reset viewport zoom immediately before modal renders
    const vp = document.querySelector('meta[name="viewport"]');
    if (vp) vp.setAttribute('content', LOCKED_VIEWPORT);
    window.scrollTo(0, 0);
    document.documentElement.scrollTop = 0;
    document.body.scrollTop = 0;
    const tileKeyClick = `${colIndex}-${rowIndex}`;
    const isTrapTileClick = !!trapTiles[tileKeyClick];
    const isGoldenClick = goldenTile === tileKeyClick;

    // Remember what the team has right now so closing this question without
    // answering can hand every help back.
    tileSnapshotRef.current = { teamLifelines, usedPassToOther, giftHelps };
    passPendingRef.current = false;
    setGiftResult(null);

    setCurrentTile({ colIndex, rowIndex, category, points });
    setCurrentQuestion(null);
    setAnswered(false);
    setSelectedAnswer(null);
    setIsCorrect(false);
    setActiveLifeline(null);
    setTrapActiveForTile(false);
    setRemovedAnswers([]);
    setFriendKey(null);
    setRestTarget(null);
    setTwoAnswersMode(false);
    setWrongAnswers([]);
    setGiftOffer(null);
    setGiftEmpty(false);
    setLoading(false);
    setModalPhase('lifeline-before');
    setStealMode(false);
    stopTimer();

    // Check if this is the lucky cell for the losing team — not allowed on bonus/trap tiles
    const isBonusTile = !!bonusTiles[`${colIndex}-${rowIndex}`];
    const isLucky = !isBonusTile && !isTrapTileClick && !isGoldenClick && !luckyUsed && luckyCell &&
      luckyCell.col === colIndex && luckyCell.row === rowIndex &&
      luckyCell.losingTeam === currentTeam;
    setLuckyDoubleActive(isLucky);

    if (isLucky) {
      // Show popup first, then open modal after 4s
      setShowLuckyPopup(true);
      setTimeout(() => {
        setShowLuckyPopup(false);
        sounds.modalOpen();
        setModalOpen(true);
      }, 4000);
    } else {
      sounds.modalOpen();
      setModalOpen(true);
    }
  }, [stopTimer, luckyCell, luckyUsed, currentTeam, categories, trapTiles, goldenTile, bonusTiles, teamLifelines, usedPassToOther, giftHelps]);

  const loadQuestion = useCallback(async () => {
    if (!currentTile) return;
    setLoading(true);
    setModalPhase('loading');
    const tileKey = `${currentTile.colIndex}-${currentTile.rowIndex}`;
    const isTrap = !!trapTiles[tileKey];
    // The golden tile stays shut for a team that hasn't earned it
    if (tileKey === goldenTile && !goldenAvailable({ goldenTile, goldenOwner, team: currentTeam, answeredTiles, numCategories: categories.length })) return;
    let fetchCategory = currentTile.category;
    if (isTrap && categories.length > 0) {
      const otherCats = categories.filter(c => c !== currentTile.category);
      const pool = otherCats.length > 0 ? otherCats : categories;
      fetchCategory = pool[Math.floor(Math.random() * pool.length)];
    }
    const q = await getQuestion(fetchCategory, currentTile.points);
    setLoading(false);
    if (!q) {
      // No questions in bank for this category — skip tile without giving points
      const tileKey = `${currentTile.colIndex}-${currentTile.rowIndex}`;
      setAnsweredTiles(prev => new Set([...prev, tileKey]));
      setCurrentTeam(prev => (prev === 1 ? 2 : 1));
      // nothing was played — hand back any help pressed before the question
      if (tileSnapshotRef.current) {
        setTeamLifelines(tileSnapshotRef.current.teamLifelines);
        setUsedPassToOther(tileSnapshotRef.current.usedPassToOther);
        setGiftHelps(tileSnapshotRef.current.giftHelps);
        tileSnapshotRef.current = null;
      }
      passPendingRef.current = false;
      setModalOpen(false);
      setModalPhase('lifeline-before');
      return;
    }
    setCurrentQuestion(q);
    setModalPhase('question');
    const passed = passPendingRef.current;
    passPendingRef.current = false;
    const timerDuration = passed ? 10 : quickTimerActiveFor !== null ? 15 : 30;
    setQuickTimerActiveFor(null);
    // If استريح lifeline was used, immediately enter steal mode so the other team answers
    setActiveLifeline(prev => {
      if (prev === 'rest') {
        setStealMode(true);
        beginQuestionTimer(q, timerDuration);
      } else {
        beginQuestionTimer(q, timerDuration);
      }
      return prev;
    });
  }, [currentTile, getQuestion, startTimer, beginQuestionTimer, quickTimerActiveFor, trapTiles, goldenTile, goldenOwner, currentTeam, answeredTiles, categories]);

  // Only these two helps can be won as gifts and stack on top of the team's own use.
  const handleUseLifeline = useCallback((lifelineId) => {
    const stackable = lifelineId === 'friend' || lifelineId === 'callFriend';
    const alreadyUsed = !!teamLifelines[currentTeam]?.[lifelineId];
    const giftLeft = giftHelps[currentTeam]?.[lifelineId] || 0;
    if (alreadyUsed && !(stackable && giftLeft > 0)) return;
    if (!currentQuestion && lifelineId !== 'trap') return;

    // Keys still on screen — what a help can act on
    const liveKeys = currentQuestion
      ? Object.keys(currentQuestion.options || {}).filter(k => currentQuestion.options[k] && !removedAnswers.includes(k) && !wrongAnswers.includes(k))
      : [];

    if (lifelineId === 'callFriend') {
      const wrong = liveKeys.filter(k => k !== currentQuestion.correct);
      if (!wrong.length) return; // nothing left to scratch — don't burn the help
      setRemovedAnswers(prev => [...prev, wrong[Math.floor(Math.random() * wrong.length)]]);
    } else if (lifelineId === 'friend') {
      setFriendKey(friendSuggestion(currentQuestion.correct, liveKeys));
    } else if (lifelineId === 'twoAnswers') {
      setTwoAnswersMode(true);
    } else if (lifelineId === 'trap') {
      setTrapActiveForTile(true);
    }

    // The team's own use is spent first; once it's gone a gifted use is.
    if (!alreadyUsed) {
      setTeamLifelines(prev => ({
        ...prev,
        [currentTeam]: { ...prev[currentTeam], [lifelineId]: true },
      }));
    } else {
      setGiftHelps(prev => ({
        ...prev,
        [currentTeam]: { ...prev[currentTeam], [lifelineId]: giftLeft - 1 },
      }));
    }
    setActiveLifeline(lifelineId);
  }, [currentTeam, currentQuestion, teamLifelines, giftHelps, removedAnswers, wrongAnswers]);

  const handleRestSubmit = useCallback((playerName) => {
    setRestTarget(playerName);
  }, []);

  const handleAnswer = useCallback((key) => {
    if (!currentQuestion || !currentTile) return;

    const correct = key === currentQuestion.correct;

    if (wrongAnswers.includes(key)) return; // already marked wrong

    // ✌️ two answers: the first miss is free, the team picks again
    if (twoAnswersMode && !correct && wrongAnswers.length === 0) {
      setWrongAnswers([key]);
      return;
    }

    if (!correct && !stealMode) {
      stopTimer();
      setWrongAnswers(prev => [...prev, key]); // keep every miss red
      setStealMode(true);
      startTimer(10);
      return;
    }

    stopTimer();
    if (!correct) setWrongAnswers(prev => [...prev, key]);
    setSelectedAnswer(key);
    setIsCorrect(correct);
    setAnswered(true);

    if (correct) {
      sounds.correct();
    } else {
      sounds.wrong();
    }

    const tileKey = `${currentTile.colIndex}-${currentTile.rowIndex}`;
    const bonusTier = bonusTiles[tileKey] || null;
    const bonusCfg = bonusTier ? BONUS_CONF[bonusTier] : null;

    // Base points — apply bonus multiplier if correct on a bonus tile
    let rawPts = currentTile.points;
    if (bonusCfg && correct) rawPts = Math.round(rawPts * bonusCfg.mult);
    // ⭐ Golden question: 800 for the team that opened it, 1000 for the other
    // team's one chance if the first team misses.
    const isGoldenTile = goldenTile === tileKey;
    if (isGoldenTile) rawPts = stealMode ? GOLDEN_STEAL_REWARD : GOLDEN_REWARD;

    const scoringTeam = stealMode ? (currentTeam === 1 ? 2 : 1) : currentTeam;
    // Apply lucky double only when the losing team (non-steal) answers correctly — never on bonus tiles
    const isLuckyScore = luckyDoubleActive && !stealMode && correct && !bonusCfg;
    const pts = isLuckyScore ? rawPts * 2 : rawPts;

    if (isLuckyScore) {
      setLuckyUsed(true);
      setLuckyCell(null);
      try { sessionStorage.removeItem('luckyCell'); } catch {}
    }

    const delta = { 1: 0, 2: 0 }; // net score change this resolution — for report-reversal

    if (correct) {
      delta[scoringTeam] += pts;
      setTeams(prev => ({
        ...prev,
        [scoringTeam]: {
          ...prev[scoringTeam],
          score: prev[scoringTeam].score + pts,
          scoreKey: prev[scoringTeam].scoreKey + 1,
        },
      }));

      if (trapActiveForTile && !stealMode) {
        const opponent = currentTeam === 1 ? 2 : 1;
        delta[opponent] -= currentTile.points;
        setTeams(prev => ({
          ...prev,
          [opponent]: {
            ...prev[opponent],
            score: prev[opponent].score - currentTile.points,
            scoreKey: prev[opponent].scoreKey + 1,
          },
        }));
      }

      // 🎁 Marked gift tile: the team that answered correctly is offered a
      // surprise box (open it or skip it, without knowing what's inside).
      if (tileKey in giftTiles) {
        const gift = giftTiles[tileKey];
        if (gift) setGiftOffer({ team: scoringTeam, gift });
        else setGiftEmpty(true);
      }
    } else {
      // Wrong answer (both teams missed) — apply bonus penalty to the original team
      if (bonusCfg) {
        delta[currentTeam] -= bonusCfg.penalty;
        setTeams(prev => ({
          ...prev,
          [currentTeam]: {
            ...prev[currentTeam],
            score: prev[currentTeam].score - bonusCfg.penalty,
            scoreKey: prev[currentTeam].scoreKey + 1,
          },
        }));
      }
    }

    // Trap tile penalty: the team that picked the tile always loses the tile's points
    // UNLESS they answered it correctly themselves (correct + not steal mode)
    const trapPts = trapTiles[tileKey];
    if (trapPts && !(correct && !stealMode)) {
      delta[currentTeam] -= trapPts;
      setTeams(prev => ({
        ...prev,
        [currentTeam]: {
          ...prev[currentTeam],
          score: prev[currentTeam].score - trapPts,
          scoreKey: prev[currentTeam].scoreKey + 1,
        },
      }));
    }

    lastAnswerDeltaRef.current = delta;
  }, [currentQuestion, currentTile, currentTeam, activeLifeline, trapActiveForTile, twoAnswersMode, wrongAnswers, stealMode, stopTimer, startTimer, luckyDoubleActive, bonusTiles, trapTiles, goldenTile, giftTiles]);

  // The team's choice on the surprise box. Opening applies the gift (points go
  // into the question's score delta so a later report can still reverse it).
  const handleGiftDecision = useCallback((open) => {
    if (!giftOffer) return;
    const { team, gift } = giftOffer;
    if (open) {
      if (gift.kind === 'points') {
        lastAnswerDeltaRef.current = { ...lastAnswerDeltaRef.current, [team]: (lastAnswerDeltaRef.current[team] || 0) + gift.value };
        setTeams(prev => ({
          ...prev,
          [team]: { ...prev[team], score: prev[team].score + gift.value, scoreKey: prev[team].scoreKey + 1 },
        }));
      } else {
        setGiftHelps(prev => ({
          ...prev,
          [team]: { ...prev[team], [gift.id]: (prev[team]?.[gift.id] || 0) + 1 },
        }));
        lastGiftRef.current = { team, gift };
      }
      setGiftResult({ team, gift });
    }
    setGiftOffer({ team, gift, opened: !!open });
  }, [giftOffer]);

  // Called when a question gets reported — QuestionModal has already
  // fetched the replacement (newQ) and reported it to Supabase. If it was
  // already answered, reverse whatever that resolution changed and put the
  // tile back into a fresh, unanswered state so the same team can try the
  // new question fairly, no points lost or kept from the bad question.
  const handleQuestionReported = useCallback((newQ, wasAnswered) => {
    if (wasAnswered) {
      const delta = lastAnswerDeltaRef.current || { 1: 0, 2: 0 };
      setTeams(prev => {
        const next = { ...prev };
        if (delta[1]) next[1] = { ...prev[1], score: prev[1].score - delta[1], scoreKey: prev[1].scoreKey + 1 };
        if (delta[2]) next[2] = { ...prev[2], score: prev[2].score - delta[2], scoreKey: prev[2].scoreKey + 1 };
        return next;
      });
      lastAnswerDeltaRef.current = { 1: 0, 2: 0 };

      // Take back a gifted help too (gift points are already inside `delta`)
      const g = lastGiftRef.current;
      if (g?.gift?.kind === 'help') {
        setGiftHelps(prev => ({
          ...prev,
          [g.team]: { ...prev[g.team], [g.gift.id]: Math.max(0, (prev[g.team]?.[g.gift.id] || 0) - 1) },
        }));
      }
      lastGiftRef.current = null;
      setGiftResult(null);
      setGiftOffer(null);
      setGiftEmpty(false);

      stopTimer();
      setStealMode(false);
      setWrongAnswers([]);
      setAnswered(false);
      setSelectedAnswer(null);
      setIsCorrect(false);
      if (newQ) beginQuestionTimer(newQ, 30);
    }
    if (newQ) setCurrentQuestion(newQ);
  }, [stopTimer, startTimer]);

  const handleLuckyResult = useCallback((teamNum, delta, effects = {}) => {
    sounds.lucky();
    const opponent = teamNum === 1 ? 2 : 1;

    // Mark lucky used — extraLucky resets the button so they can spin again
    setUsedLucky(prev => ({
      ...prev,
      [teamNum]: !effects.extraLucky,
      ...(effects.cancelOpponentLucky ? { [opponent]: true } : {}),
    }));

    // Cancel opponent's quick timer
    if (effects.cancelOpponentTimer) {
      setUsedQuickTimer(prev => ({ ...prev, [opponent]: true }));
    }

    // Cancel own quick timer
    if (effects.cancelSelfTimer) {
      setUsedQuickTimer(prev => ({ ...prev, [teamNum]: true }));
    }

    // Points: positive = current team gains, opponent loses; negative = current team loses, opponent gains
    if (delta > 0) {
      setTeams(prev => ({
        ...prev,
        [teamNum]:  { ...prev[teamNum],  score: prev[teamNum].score + delta,  scoreKey: prev[teamNum].scoreKey + 1 },
        [opponent]: { ...prev[opponent], score: prev[opponent].score - delta, scoreKey: prev[opponent].scoreKey + 1 },
      }));
    } else if (delta < 0) {
      const loss = Math.abs(delta);
      setTeams(prev => ({
        ...prev,
        [teamNum]:  { ...prev[teamNum],  score: prev[teamNum].score - loss,  scoreKey: prev[teamNum].scoreKey + 1 },
        [opponent]: { ...prev[opponent], score: prev[opponent].score + loss, scoreKey: prev[opponent].scoreKey + 1 },
      }));
    }
  }, []);

  const handleQuickTimer = useCallback((teamNum) => {
    setUsedQuickTimer(prev => ({ ...prev, [teamNum]: true }));
    setQuickTimerActiveFor(teamNum);
  }, []);

  const handleAdjustScore = useCallback((teamNum, delta) => {
    setTeams(prev => ({
      ...prev,
      [teamNum]: {
        ...prev[teamNum],
        score: prev[teamNum].score + delta,
        scoreKey: prev[teamNum].scoreKey + 1,
      },
    }));
  }, []);

  // 🎯 اسرق يا غالي — only offered on the screen before the question is shown.
  // The team gives the question away unseen; the other team answers it on a
  // 10-second clock.
  const handlePassToOther = useCallback(() => {
    if (modalPhase !== 'lifeline-before' || usedPassToOther[currentTeam]) return;
    setUsedPassToOther(prev => ({ ...prev, [currentTeam]: true }));
    passPendingRef.current = true;
    setStealMode(true);
    loadQuestion();
  }, [modalPhase, usedPassToOther, currentTeam, loadQuestion]);

  const handleCloseModal = useCallback(() => {
    stopTimer();

    if (answered && currentTile) {
      // Question was answered — mark tile as used and switch teams
      const tileKey = `${currentTile.colIndex}-${currentTile.rowIndex}`;
      setAnsweredTiles(prev => {
        const next = new Set([...prev, tileKey]);
        if (next.size >= TOTAL_TILES) setGamePhase('finished');
        return next;
      });
      setCurrentTeam(prev => (prev === 1 ? 2 : 1));
    }
    // If not answered — tile stays available, team stays the same, and every
    // help pressed on this question is handed back (the close may have been a
    // mistake, and the next try gets a fresh question anyway).
    if (!answered && tileSnapshotRef.current) {
      const snap = tileSnapshotRef.current;
      setTeamLifelines(snap.teamLifelines);
      setUsedPassToOther(snap.usedPassToOther);
      setGiftHelps(snap.giftHelps);
    }
    tileSnapshotRef.current = null;
    passPendingRef.current = false;
    setActiveLifeline(null);
    setTrapActiveForTile(false);
    setFriendKey(null);
    setRemovedAnswers([]);
    setTwoAnswersMode(false);
    setGiftResult(null);
    setGiftOffer(null);
    setGiftEmpty(false);

    setStealMode(false);
    setModalOpen(false);
    setModalPhase('lifeline-before');
  }, [answered, currentTile, stopTimer]);

  // Exit without ending — game stays saved, player can resume by name
  const handleExit = useCallback(() => {
    // Without this, a question left open mid-answer when exiting would
    // silently pop back up the instant the board re-renders on re-entry —
    // Game.jsx stays mounted across this transition, so modalOpen/
    // currentQuestion otherwise carry over untouched.
    setModalOpen(false);
    setCurrentQuestion(null);
    setGameName(null);
  }, []);

  // Restart — keep same categories, reset scores/tiles/lifelines/questions
  const [showRestartConfirm, setShowRestartConfirm] = useState(false);

  const handleRestartGame = useCallback(async () => {
    resetQuestionCache();
    usedAnswersRef.current = {};
    // Same leftover-modal risk as handleExit — clear it before rebuilding
    // the board so a stale question can't reappear.
    setModalOpen(false);
    setCurrentQuestion(null);
    // Reset Supabase used flags so all questions are available again
    const { resetAllQuestions } = await import('../utils/supabaseClient');
    resetAllQuestions().catch(() => {});
    setAnsweredTiles(new Set());
    setReadyTiles(new Set());
    setTeams({ 1: { name: teams[1].name, score: 0, scoreKey: 0 }, 2: { name: teams[2].name, score: 0, scoreKey: 0 } });
    setCurrentTeam(1);
    setTeamLifelines({ 1: {}, 2: {} });
    setUsedLucky({ 1: false, 2: false });
    setUsedQuickTimer({ 1: false, 2: false });
    setUsedPassToOther({ 1: false, 2: false });
    setLuckyCell(null);
    setLuckyUsed(false);
    setLuckyDoubleActive(false);
    setShowLuckyPopup(false);
    const bonusTilesVal = generateBonusTiles(categories.length);
    setBonusTiles(bonusTilesVal);
    applySpecialTiles(categories.length, bonusTilesVal);
    setGamePhase('playing');
    if (categories.length > 0) startPregeneration(categories);
  }, [teams, categories, startPregeneration, generateBonusTiles, applySpecialTiles]);

  const handlePlayAgain = useCallback(() => {
    resetQuestionCache();
    usedAnswersRef.current = {};
    if (gameName) clearSession(gameName);
    // Same leftover-modal risk as handleExit/handleRestartGame.
    setModalOpen(false);
    setCurrentQuestion(null);
    try { sessionStorage.removeItem('luckyCell'); } catch {}
    setLuckyCell(null);
    setLuckyUsed(false);
    setLuckyDoubleActive(false);
    setShowLuckyPopup(false);
    setGameName(null);
    setReadyTiles(new Set());
    setGamePhase('setup');
    setCategories([]);
    setTeams({ 1: { name: '', score: 0, scoreKey: 0 }, 2: { name: '', score: 0, scoreKey: 0 } });
    setCurrentTeam(1);
    setAnsweredTiles(new Set());
    setTeamLifelines({ 1: {}, 2: {} });
    setUsedLucky({ 1: false, 2: false });
    setUsedQuickTimer({ 1: false, 2: false });
    setUsedPassToOther({ 1: false, 2: false });
    setQuickTimerActiveFor(null);
    setGiftTiles({});
    setGiftHelps({ 1: {}, 2: {} });
    setTrapTiles({});
    setGoldenTile(null);
    setGoldenOwner(null);
    setGiftOffer(null);
  }, [gameName]);



  // Zoom state
  const [zoom, setZoom] = useState(0.9);

  // End game confirmation
  const [showEndConfirm, setShowEndConfirm] = useState(false);

  const handleEnterGameName = useCallback(async (name) => {
    setGameName(name);
    // Defense in depth alongside the handleExit/handlePlayAgain/
    // handleRestartGame fixes — never let a resumed session's board
    // render with a leftover question modal already open.
    setModalOpen(false);
    setCurrentQuestion(null);
    const existing = await loadSession(name);
    if (existing?.gamePhase) {
      // Resume saved game
      setGamePhase(existing.gamePhase);
      if (existing.categories) setCategories(existing.categories);
      if (existing.teams) setTeams(existing.teams);
      if (existing.currentTeam) setCurrentTeam(existing.currentTeam);
      if (existing.answeredTiles) setAnsweredTiles(new Set(existing.answeredTiles));
      if (existing.teamLifelines) setTeamLifelines(existing.teamLifelines);
      if (existing.usedLucky) setUsedLucky(existing.usedLucky);
      if (existing.usedQuickTimer) setUsedQuickTimer(existing.usedQuickTimer);
      if (existing.bonusTiles) setBonusTiles(existing.bonusTiles);
      // Older saves had one 600-pt trap and no golden tile
      setTrapTiles(existing.trapTiles || (existing.trapTile ? { [existing.trapTile]: 600 } : {}));
      setGoldenTile(existing.goldenTile ?? null);
      setGoldenOwner(existing.goldenOwner ?? null);
      // Games saved before gifts existed simply have none
      setGiftTiles(existing.giftTiles || {});
      setGiftHelps(existing.giftHelps || { 1: {}, 2: {} });
      if (existing.gamePhase === 'playing' && existing.categories?.length > 0) {
        startPregeneration(existing.categories);
      }
    } else {
      // New game — reset all state to defaults
      setGamePhase('setup');
      setCategories([]);
      setTeams({ 1: { name: '', score: 0, scoreKey: 0 }, 2: { name: '', score: 0, scoreKey: 0 } });
      setCurrentTeam(1);
      setAnsweredTiles(new Set());
      setTeamLifelines({ 1: {}, 2: {} });
      setUsedLucky({ 1: false, 2: false });
      setUsedQuickTimer({ 1: false, 2: false });
      setGiftTiles({});
      setGiftHelps({ 1: {}, 2: {} });
      setTrapTiles({});
      setGoldenTile(null);
      setGoldenOwner(null);
    }
  }, [startPregeneration]);

  if (!gameName) {
    return <GameNameScreen onEnter={handleEnterGameName} />;
  }

  if (gamePhase === 'setup') {
    return <SetupScreen onStartGame={handleStartGame} onBack={handleExit} gameName={gameName} />;
  }

  if (gamePhase === 'finished') {
    return (
      <WinnerScreen
        team1={teams[1]}
        team2={teams[2]}
        onPlayAgain={handlePlayAgain}
      />
    );
  }

  return (
    <div
      className="min-h-screen flex flex-col relative overflow-hidden"
      style={{ background: '#050000' }}
    >
      {/* ── Full-screen horror image background ── */}
      <div className="fixed inset-0 pointer-events-none" style={{ background: '#050000', zIndex: 0 }} />
      <div className="fixed inset-0 pointer-events-none" style={{
        backgroundImage: 'url(/bg-game-horror.jpeg)',
        backgroundSize: 'cover',
        backgroundPosition: 'center',
        zIndex: 0,
      }} />
      <div className="fixed inset-0 pointer-events-none" style={{
        background: 'rgba(0,0,0,0.45)',
        zIndex: 0,
      }} />

      {/* ── Subtle horror atmosphere ── */}
      <style>{`
        @keyframes skullFloat {
          0%,100% { transform: translateY(0) rotate(-4deg); opacity:0.18; }
          50%      { transform: translateY(-10px) rotate(4deg); opacity:0.28; }
        }
        @keyframes fogPulse {
          0%,100% { opacity: 0.12; }
          50%      { opacity: 0.22; }
        }
        @keyframes teamGlowPulse {
          0%,100% { opacity: 0.85; transform: scaleY(1); }
          50%      { opacity: 1; transform: scaleY(1.04); }
        }
      `}</style>

      {/* ── Fixed side score columns ── */}
      {(() => {
        const s1 = teams[1].score, s2 = teams[2].score;
        const tied = s1 === s2;
        // Team 1 = always red, Team 2 = always blue
        const color1 = currentTeam === 1 ? '#FF4444' : tied ? '#CC3333' : s1 > s2 ? '#FF6666' : '#993333';
        const color2 = currentTeam === 2 ? '#4499ff' : tied ? '#2266cc' : s2 > s1 ? '#66aaff' : '#114488';
        const border1 = currentTeam === 1 ? 'rgba(255,50,50,0.7)' : 'rgba(180,0,0,0.3)';
        const border2 = currentTeam === 2 ? 'rgba(50,130,255,0.7)' : 'rgba(0,60,180,0.3)';
        const bg1 = currentTeam === 1 ? 'rgba(80,0,0,0.65)' : 'rgba(0,0,0,0.55)';
        const bg2 = currentTeam === 2 ? 'rgba(0,20,80,0.65)' : 'rgba(0,0,0,0.55)';
        const colStyle = (bg, border) => ({
          position: 'fixed', top: 0, bottom: 0, width: 52,
          display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', gap: 8,
          background: bg, borderWidth: 0,
          borderStyle: 'solid', borderColor: border,
          zIndex: 15, pointerEvents: 'none', backdropFilter: 'blur(4px)',
        });
        const nameStyle = {
          writingMode: 'vertical-rl', textOrientation: 'mixed',
          fontFamily: 'var(--font-cairo)', fontWeight: 800, fontSize: 12,
          color: 'rgba(255,255,255,0.8)', letterSpacing: 1,
          maxHeight: 120, overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap',
        };
        const scoreStyle = (color) => ({
          fontFamily: 'var(--font-cairo)', fontWeight: 900, fontSize: 22,
          color, textShadow: `0 0 12px ${color}`, lineHeight: 1, textAlign: 'center',
        });
        return (
          <>
            {/* Right edge — Team 1 (red) */}
            <div style={{ ...colStyle(bg1, border1), right: 0, borderLeftWidth: 2 }}>
              <span style={nameStyle}>{teams[1].name}</span>
              <div style={{ width: 28, height: 1, background: 'rgba(255,80,80,0.3)' }} />
              <span style={scoreStyle(color1)}>{s1}</span>
              {s1 > s2 && !tied && <span style={{ fontSize: 16 }}>🏆</span>}
            </div>
            {/* Left edge — Team 2 (blue) */}
            <div style={{ ...colStyle(bg2, border2), left: 0, borderRightWidth: 2 }}>
              <span style={{ ...nameStyle, writingMode: 'vertical-lr', transform: 'rotate(180deg)' }}>{teams[2].name}</span>
              <div style={{ width: 28, height: 1, background: 'rgba(80,130,255,0.3)' }} />
              <span style={scoreStyle(color2)}>{s2}</span>
              {s2 > s1 && !tied && <span style={{ fontSize: 16 }}>🏆</span>}
            </div>
          </>
        );
      })()}

      {/* Floating skull decorations */}
      <div className="fixed pointer-events-none select-none" style={{ left: '8%', top: '28%', fontSize: 36, animation: 'skullFloat 5s ease-in-out infinite', zIndex: 2 }}>💀</div>
      <div className="fixed pointer-events-none select-none" style={{ right: '8%', top: '38%', fontSize: 30, animation: 'skullFloat 6s ease-in-out infinite 1.2s', zIndex: 2 }}>💀</div>

      {/* Dark bottom fog */}
      <div className="fixed bottom-0 left-0 right-0 pointer-events-none" style={{
        height: '20vh',
        background: 'linear-gradient(to top, rgba(60,0,0,0.25) 0%, transparent 100%)',
        animation: 'fogPulse 5s ease-in-out infinite',
        zIndex: 2,
      }} />

      {showLuckyPopup && <LuckyDoublePopup teamName={luckyCell ? teams[luckyCell.losingTeam]?.name : ''} />}

      {!modalOpen && <FirstTimeTips storageKey="mn_tips_board_v1" tips={BOARD_TIPS} />}

      <ScoreBar team1={teams[1]} team2={teams[2]} currentTeam={currentTeam} onAdjust={handleAdjustScore} onBack={handleExit} modalOpen={modalOpen} />

      {gameName && (
        <div
          className="relative text-center font-tajawal"
          style={{ fontSize: 11, color: 'rgba(255,215,0,0.75)', zIndex: 6, marginTop: -4 }}
        >
          🎮 {gameName}
        </div>
      )}

      {/* ── Active-team glow beam under score bar ── */}
      {/* Outer wide bloom */}
      <div
        key={`glow-outer-${currentTeam}`}
        className="fixed pointer-events-none"
        style={{
          top: 0,
          right: currentTeam === 1 ? 0 : 'auto',
          left: currentTeam === 2 ? 0 : 'auto',
          width: '70%',
          height: 420,
          zIndex: 4,
          animation: 'teamGlowPulse 2s ease-in-out infinite',
          background: currentTeam === 1
            ? 'radial-gradient(ellipse 90% 100% at 95% 0%, rgba(220,0,0,0.7) 0%, rgba(180,0,0,0.35) 35%, rgba(120,0,0,0.12) 60%, transparent 80%)'
            : 'radial-gradient(ellipse 90% 100% at 5% 0%, rgba(30,100,255,0.7) 0%, rgba(20,70,220,0.35) 35%, rgba(10,40,150,0.12) 60%, transparent 80%)',
        }}
      />
      {/* Inner tight bright core */}
      <div
        key={`glow-inner-${currentTeam}`}
        className="fixed pointer-events-none"
        style={{
          top: 0,
          right: currentTeam === 1 ? 0 : 'auto',
          left: currentTeam === 2 ? 0 : 'auto',
          width: '40%',
          height: 280,
          zIndex: 5,
          animation: 'teamGlowPulse 2s ease-in-out infinite 0.3s',
          background: currentTeam === 1
            ? 'radial-gradient(ellipse 70% 80% at 95% 0%, rgba(255,30,30,0.9) 0%, rgba(220,0,0,0.5) 25%, rgba(160,0,0,0.18) 55%, transparent 75%)'
            : 'radial-gradient(ellipse 70% 80% at 5% 0%, rgba(60,130,255,0.9) 0%, rgba(30,90,255,0.5) 25%, rgba(15,55,200,0.18) 55%, transparent 75%)',
        }}
      />

      <SpecialCards
        team1={teams[1]}
        team2={teams[2]}
        currentTeam={currentTeam}
        usedLucky={usedLucky}
        usedQuickTimer={usedQuickTimer}
        onLuckyResult={handleLuckyResult}
        onQuickTimer={handleQuickTimer}
      />

      {/* Zoom controls */}
      <div
        className="gb-zoom-controls flex items-center justify-center gap-3 py-2"
        style={{ transform: `scale(${1 / zoom})`, position: 'relative', zIndex: 5 }}
      >
        <button
          onClick={() => setZoom(z => Math.max(0.5, +(z - 0.1).toFixed(1)))}
          className="gb-zoom-btn w-8 h-8 rounded-full flex items-center justify-center transition-colors"
          style={{ background: 'rgba(139,0,0,0.3)', color: '#FF6666', border: '1px solid #4a0000' }}
        >
          <ZoomOut className="w-4 h-4" />
        </button>
        <input
          type="range" min="0.5" max="1.5" step="0.05" value={zoom}
          onChange={(e) => setZoom(parseFloat(e.target.value))}
          className="gb-zoom-slider w-32 accent-primary"
        />
        <button
          onClick={() => setZoom(z => Math.min(1.5, +(z + 0.1).toFixed(1)))}
          className="gb-zoom-btn w-8 h-8 rounded-full flex items-center justify-center transition-colors"
          style={{ background: 'rgba(139,0,0,0.3)', color: '#FF6666', border: '1px solid #4a0000' }}
        >
          <ZoomIn className="w-4 h-4" />
        </button>
        <span className="text-xs font-cairo w-10 text-center" style={{ color: '#FF6666' }}>{Math.round(zoom * 100)}%</span>

        {/* Restart Game button */}
        <button
          onClick={() => setShowRestartConfirm(true)}
          className="gb-action-btn"
          style={{
            marginLeft: 8,
            padding: '4px 14px',
            borderRadius: 8,
            background: 'rgba(0,50,0,0.75)',
            border: '1px solid rgba(0,180,0,0.5)',
            color: '#99FF99',
            fontFamily: 'var(--font-cairo)',
            fontWeight: 800,
            fontSize: 13,
            cursor: 'pointer',
            letterSpacing: 0.3,
          }}
        >
          إعادة اللعبة
        </button>

        {/* End Game button */}
        <button
          onClick={() => setShowEndConfirm(true)}
          className="gb-action-btn"
          style={{
            marginRight: 8,
            padding: '4px 14px',
            borderRadius: 8,
            background: 'rgba(100,0,0,0.75)',
            border: '1px solid rgba(220,0,0,0.6)',
            color: '#FF9999',
            fontFamily: 'var(--font-cairo)',
            fontWeight: 800,
            fontSize: 13,
            cursor: 'pointer',
            letterSpacing: 0.3,
          }}
        >
          إنهاء اللعبة
        </button>
      </div>

      <div
        className="gb-board-wrapper flex-1 py-4 overflow-auto relative"
        style={{ transform: `scale(${zoom})`, transformOrigin: 'top center', transition: 'transform 0.2s ease', zIndex: 5 }}
      >
        <GameBoard
          categories={categories}
          answeredTiles={answeredTiles}
          onTileClick={handleTileClick}
          teamNames={[teams[1].name, teams[2].name]}
          readyTiles={readyTiles}
          bonusTiles={bonusTiles}
          trapTiles={trapTiles}
          goldenTile={goldenTile}
          giftTiles={giftTiles}
        />
      </div>

      {/* Restart Game confirmation overlay */}
      {showRestartConfirm && createPortal(
        <div style={{
          position: 'fixed', inset: 0, zIndex: 99999,
          display: 'flex', alignItems: 'center', justifyContent: 'center',
          background: 'rgba(0,0,0,0.82)', backdropFilter: 'blur(6px)',
        }}>
          <div style={{
            background: 'linear-gradient(160deg, #001a00 0%, #000d00 100%)',
            border: '1.5px solid rgba(0,180,0,0.4)',
            borderRadius: 16, padding: '32px 36px',
            display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 20,
            boxShadow: '0 0 40px rgba(0,150,0,0.25)',
            minWidth: 280,
          }}>
            <span style={{ fontSize: 40 }}>🔄</span>
            <p style={{
              fontFamily: 'var(--font-cairo)', fontWeight: 800, fontSize: 20,
              color: '#E0FFE0', textAlign: 'center', margin: 0, direction: 'rtl',
            }}>
              إعادة اللعبة؟
            </p>
            <p style={{
              fontFamily: 'var(--font-cairo)', fontWeight: 600, fontSize: 14,
              color: 'rgba(180,255,180,0.7)', textAlign: 'center', margin: 0, direction: 'rtl',
            }}>
              سيتم إعادة ضبط النقاط والأسئلة مع الاحتفاظ بنفس الفئات
            </p>
            <div style={{ display: 'flex', gap: 12, marginTop: 4 }}>
              <button
                onClick={() => { setShowRestartConfirm(false); handleRestartGame(); }}
                style={{
                  padding: '10px 28px', borderRadius: 10,
                  background: 'rgba(0,140,0,0.85)', border: '1px solid rgba(0,220,0,0.5)',
                  color: '#E0FFE0', fontFamily: 'var(--font-cairo)', fontWeight: 800,
                  fontSize: 15, cursor: 'pointer',
                }}
              >
                نعم، أعِد اللعبة
              </button>
              <button
                onClick={() => setShowRestartConfirm(false)}
                style={{
                  padding: '10px 22px', borderRadius: 10,
                  background: 'rgba(255,255,255,0.07)', border: '1px solid rgba(255,255,255,0.15)',
                  color: 'rgba(255,255,255,0.7)', fontFamily: 'var(--font-cairo)', fontWeight: 700,
                  fontSize: 15, cursor: 'pointer',
                }}
              >
                رجوع
              </button>
            </div>
          </div>
        </div>,
        document.body
      )}

      {/* End Game confirmation overlay */}
      {showEndConfirm && createPortal(
        <div style={{
          position: 'fixed', inset: 0, zIndex: 99999,
          display: 'flex', alignItems: 'center', justifyContent: 'center',
          background: 'rgba(0,0,0,0.82)', backdropFilter: 'blur(6px)',
        }}>
          <div style={{
            background: 'linear-gradient(160deg, #1a0000 0%, #0d0000 100%)',
            border: '1.5px solid rgba(200,0,0,0.5)',
            borderRadius: 16, padding: '32px 36px',
            display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 20,
            boxShadow: '0 0 40px rgba(180,0,0,0.3)',
            minWidth: 280,
          }}>
            <span style={{ fontSize: 40 }}>⚠️</span>
            <p style={{
              fontFamily: 'var(--font-cairo)', fontWeight: 800, fontSize: 20,
              color: '#FFE0E0', textAlign: 'center', margin: 0, direction: 'rtl',
            }}>
              إنهاء اللعبة؟
            </p>
            <p style={{
              fontFamily: 'var(--font-cairo)', fontWeight: 600, fontSize: 14,
              color: 'rgba(255,180,180,0.7)', textAlign: 'center', margin: 0, direction: 'rtl',
            }}>
              سيتم حذف الجلسة الحالية ولا يمكن التراجع
            </p>
            <div style={{ display: 'flex', gap: 12, marginTop: 4 }}>
              <button
                onClick={() => { setShowEndConfirm(false); handlePlayAgain(); }}
                style={{
                  padding: '10px 28px', borderRadius: 10,
                  background: 'rgba(180,0,0,0.85)', border: '1px solid rgba(255,60,60,0.6)',
                  color: '#FFE0E0', fontFamily: 'var(--font-cairo)', fontWeight: 800,
                  fontSize: 15, cursor: 'pointer',
                }}
              >
                نعم، أنهِ اللعبة
              </button>
              <button
                onClick={() => setShowEndConfirm(false)}
                style={{
                  padding: '10px 22px', borderRadius: 10,
                  background: 'rgba(255,255,255,0.07)', border: '1px solid rgba(255,255,255,0.15)',
                  color: 'rgba(255,255,255,0.7)', fontFamily: 'var(--font-cairo)', fontWeight: 700,
                  fontSize: 15, cursor: 'pointer',
                }}
              >
                رجوع
              </button>
            </div>
          </div>
        </div>,
        document.body
      )}

      {/* Surprise box — open it or skip it, blind (like the solo box) */}
      {giftOffer && createPortal(
        <GiftBoxScreen
          teamName={teams[giftOffer.team]?.name}
          offer={giftOffer}
          onDecide={handleGiftDecision}
          onDone={() => setGiftOffer(null)}
        />,
        document.body
      )}

      {/* Modal rendered via portal to document.body to escape the zoom transform stacking context */}
      {modalOpen && createPortal(
        <AnimatePresence>
          <QuestionModal
            question={currentQuestion}
            loading={loading}
            category={currentTile?.category}
            points={currentTile?.points}
            currentTeam={currentTeam}
            teamNames={[teams[1].name, teams[2].name]}
            stealMode={stealMode}
            onPassToOther={handlePassToOther}
            timerSeconds={timerSeconds}
            teamLifelines={teamLifelines}
            activeLifeline={activeLifeline}
            removedAnswers={removedAnswers}
            friendKey={friendKey}
            giftHelps={giftHelps}
            giftResult={giftResult}
            restTarget={restTarget}
            onAnswer={handleAnswer}
            onUseLifeline={handleUseLifeline}
            onRestSubmit={handleRestSubmit}
            onClose={handleCloseModal}
            onShowQuestion={loadQuestion}
            answered={answered}
            selectedAnswer={selectedAnswer}
            isCorrect={isCorrect}
            twoAnswersMode={twoAnswersMode}
            wrongAnswers={wrongAnswers}
            luckyDoubleActive={luckyDoubleActive}
            passToOtherUsed={usedPassToOther[currentTeam]}
            onQuestionSwapped={(newQ) => setCurrentQuestion(newQ)}
            onReportHandled={handleQuestionReported}
            onResetTimer={() => startTimer(30)}
            onSongStarted={handleSongStarted}
            bonusTier={bonusTiles[`${currentTile?.colIndex}-${currentTile?.rowIndex}`] || null}
            bonusConf={BONUS_CONF}
            isTrapTile={!!trapTiles[`${currentTile?.colIndex}-${currentTile?.rowIndex}`]}
            trapPoints={trapTiles[`${currentTile?.colIndex}-${currentTile?.rowIndex}`] || 0}
            isGolden={goldenTile === `${currentTile?.colIndex}-${currentTile?.rowIndex}`}
            goldenLocked={goldenTile === `${currentTile?.colIndex}-${currentTile?.rowIndex}` && !goldenAvailable({ goldenTile, goldenOwner, team: currentTeam, answeredTiles, numCategories: categories.length })}
            goldenOwnerName={goldenOwner ? teams[goldenOwner].name : null}
            goldenRewards={{ reward: GOLDEN_REWARD, steal: GOLDEN_STEAL_REWARD, unlock: GOLDEN_UNLOCK_SCORE }}
            giftEmpty={giftEmpty}
          />
        </AnimatePresence>,
        document.body
      )}
    </div>
  );
}