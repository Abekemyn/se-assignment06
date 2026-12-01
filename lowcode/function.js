// Node-RED function node: validate + decide — mirrors the Python rules exactly.
// `crypto` is provided via functionGlobalContext in settings.js.
const crypto = global.get('crypto');

const SLOTS = ['09:00','10:00','11:00','12:00','13:00','14:00','15:00','16:00'];
const NAME_RE = /^[A-Za-zА-Яа-яЁёҚқҒғҰұҮүІіҢңӨөӘәҺһ'\- ]{2,60}$/;
const EMAIL_RE = /^[^@\s]+@[^@\s]+\.[^@\s]+$/;
const REF_TODAY = Date.UTC(2026, 11, 1); // 2026-12-01
const DAY = 86400000;

function str(v){ return (typeof v === 'string') ? v : ''; }
function normName(v){ return (typeof v === 'string') ? v.trim().replace(/\s+/g,' ') : ''; }

function validateDate(v){
  const s = str(v).trim();
  if(!/^\d{4}-\d{2}-\d{2}$/.test(s)) return ['date_invalid_format'];
  const p = s.split('-').map(Number);
  const d = new Date(Date.UTC(p[0], p[1]-1, p[2]));
  if(isNaN(d.getTime()) || d.getUTCMonth() !== p[1]-1 || d.getUTCDate() !== p[2]) return ['date_invalid_format'];
  const errs = [];
  const diff = Math.round((d.getTime() - REF_TODAY) / DAY);
  if(diff <= 0) errs.push('date_past');
  else if(diff > 30) errs.push('date_too_far');
  const wd = d.getUTCDay(); // 0=Sun, 6=Sat
  if(wd === 0 || wd === 6) errs.push('date_weekend');
  return errs;
}

const NAME_LETTER_RE = /[A-Za-zА-Яа-яЁёҚқҒғҰұҮүІіҢңӨөӘәҺһ]/;
const ASCII_RE = /^[\x00-\x7F]*$/;

function collectErrors(data){
  const errs = [];
  const name = str(data.name).trim();
  if(name.indexOf('<') >= 0 || name.indexOf('>') >= 0 || !NAME_RE.test(name) || !NAME_LETTER_RE.test(name)) errs.push('name_invalid');
  const email = str(data.email).trim();
  if(email.length > 254 || !ASCII_RE.test(email) || !EMAIL_RE.test(email)) errs.push('email_invalid');
  if(SLOTS.indexOf(str(data.time).trim()) < 0) errs.push('time_invalid');
  if(data.reason !== undefined && data.reason !== null){
    if(typeof data.reason !== 'string'){
      errs.push('reason_invalid_chars');
    } else {
      const r = data.reason.trim();
      if(r.indexOf('<') >= 0 || r.indexOf('>') >= 0) errs.push('reason_invalid_chars');
      else if(r.length > 200) errs.push('reason_too_long');
    }
  }
  validateDate(data.date).forEach(function(e){ errs.push(e); });
  return Array.from(new Set(errs)).sort();
}

function makeRef(name, email, date, time){
  const key = normName(name) + '|' + str(email).trim().toLowerCase() + '|' + str(date).trim() + '|' + str(time).trim();
  return 'APT-' + crypto.createHash('sha1').update(key, 'utf8').digest('hex').slice(0, 8).toUpperCase();
}

let data = msg.payload;
if(typeof data !== 'object' || data === null || Array.isArray(data)){
  msg.statusCode = 400;
  msg.payload = { status: 'rejected', errors: ['bad_request'], message: 'Invalid request body.' };
  return msg;
}

const errors = collectErrors(data);
if(errors.length){
  msg.statusCode = 200;
  msg.payload = { status: 'rejected', errors: errors, message: 'Request rejected: ' + errors.join(', ') + '.' };
  return msg;
}

const name = normName(data.name);
const email = str(data.email).trim().toLowerCase();
const date = str(data.date).trim();
const time = str(data.time).trim();
const reason = (typeof data.reason === 'string') ? data.reason.trim() : '';
msg.statusCode = 200;
msg.payload = {
  status: 'accepted',
  reference: makeRef(name, email, date, time),
  appointment: { name: name, email: email, date: date, time: time, reason: reason || null },
  message: 'Appointment request accepted.'
};
return msg;
