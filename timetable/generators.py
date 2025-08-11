import random
import copy
from .models import Teacher, Classroom, Subject, TimetableSlot
from django.db import transaction

POP_SIZE = 60
GENERATIONS = 400
MUTATION_RATE = 0.08

PERIODS_PER_DAY = 6
DAYS = 6

class Chromosome:
    def __init__(self, assignments=None):
        self.assignments = assignments or {}
        self.fitness = None

    def compute_fitness(self, teachers_map, classrooms):
        score = 0
        used = set()
        teacher_daily_count = {}
        for d in range(DAYS):
            for p in range(PERIODS_PER_DAY):
                key = (d,p)
                val = self.assignments.get(key)
                if not val:
                    score -= 2
                    continue
                t_id, s_id, c_id = val
                teacher = teachers_map.get(t_id)
                if not teacher:
                    score -= 5
                    continue
                avail = teacher.get('availability', {})
                day_key = str(d)
                if isinstance(avail, dict):
                    if not avail.get(day_key, True):
                        score -= 3
                elif isinstance(avail, list):
                    if d < len(avail) and not avail[d]:
                        score -= 3
                teacher_subjects = teacher.get('subject_ids', [])
                if teacher_subjects:
                    if s_id in teacher_subjects:
                        score += 2
                    else:
                        score -= 5
                teacher_daily_count.setdefault((t_id,d), 0)
                teacher_daily_count[(t_id,d)] += 1
                if teacher_daily_count[(t_id,d)] > teacher.get('max_per_day', PERIODS_PER_DAY):
                    score -= 2
                if c_id not in classrooms:
                    score -= 2
                key2 = (d,p,t_id)
                if key2 in used:
                    score -= 10
                else:
                    used.add(key2)
                score += 1
        self.fitness = score
        return score

def initial_population(teachers, subjects, classrooms):
    pop = []
    teacher_ids = [t.id for t in teachers]
    subject_ids = [s.id for s in subjects]
    classroom_ids = [c.id for c in classrooms]
    teacher_subject_map = {t.id: [s.id for s in t.subjects.all()] for t in teachers}

    for _ in range(POP_SIZE):
        assignments = {}
        for d in range(DAYS):
            for p in range(PERIODS_PER_DAY):
                if random.random() < 0.15:
                    continue
                t = random.choice(teacher_ids)
                t_subs = teacher_subject_map.get(t) or []
                if t_subs:
                    s = random.choice(t_subs)
                else:
                    s = random.choice(subject_ids)
                c = random.choice(classroom_ids)
                assignments[(d,p)] = (t,s,c)
        pop.append(Chromosome(assignments))
    return pop

def crossover(a: Chromosome, b: Chromosome):
    cut = random.randint(0, DAYS-1)
    child_assign = {}
    for d in range(DAYS):
        for p in range(PERIODS_PER_DAY):
            key = (d,p)
            if d <= cut:
                if key in a.assignments:
                    child_assign[key] = a.assignments[key]
            else:
                if key in b.assignments:
                    child_assign[key] = b.assignments[key]
    return Chromosome(child_assign)

def mutate(chrom: Chromosome, teachers, subjects, classrooms):
    if random.random() > MUTATION_RATE:
        return
    teacher_ids = [t.id for t in teachers]
    subject_ids = [s.id for s in subjects]
    classroom_ids = [c.id for c in classrooms]
    teacher_subject_map = {t.id: [s.id for s in t.subjects.all()] for t in teachers}
    for _ in range(random.randint(1,3)):
        d = random.randrange(DAYS)
        p = random.randrange(PERIODS_PER_DAY)
        key = (d,p)
        if random.random() < 0.6:
            t = random.choice(teacher_ids)
            t_subs = teacher_subject_map.get(t) or []
            if t_subs:
                s = random.choice(t_subs)
            else:
                s = random.choice(subject_ids)
            c = random.choice(classroom_ids)
            chrom.assignments[key] = (t,s,c)
        else:
            cur = chrom.assignments.get(key)
            if cur:
                t, _, _ = cur
                t_subs = teacher_subject_map.get(t) or []
                if t_subs:
                    s = random.choice(t_subs)
                else:
                    s = random.choice(subject_ids)
                c = random.choice(classroom_ids)
                chrom.assignments[key] = (t,s,c)
            else:
                t = random.choice(teacher_ids)
                t_subs = teacher_subject_map.get(t) or []
                s = random.choice(t_subs) if t_subs else random.choice(subject_ids)
                c = random.choice(classroom_ids)
                chrom.assignments[key] = (t,s,c)

def selection(pop):
    a = random.choice(pop)
    b = random.choice(pop)
    return a if a.fitness > b.fitness else b

@transaction.atomic
def run_genetic_algorithm(weeks=1):
    teachers_qs = list(Teacher.objects.all())
    subjects_qs = list(Subject.objects.all())
    classrooms_qs = list(Classroom.objects.all())
    if not teachers_qs or not subjects_qs or not classrooms_qs:
        return
    teachers_map = {}
    for t in teachers_qs:
        teachers_map[t.id] = {
            'availability': t.availability or {},
            'max_per_day': t.max_periods_per_day,
            'subject_ids': [s.id for s in t.subjects.all()],
        }
    pop = initial_population(teachers_qs, subjects_qs, classrooms_qs)
    classroom_map = {c.id: c for c in classrooms_qs}
    for chrom in pop:
        chrom.compute_fitness(teachers_map, classroom_map)
    best = max(pop, key=lambda c: c.fitness)
    for gen in range(GENERATIONS):
        newpop = []
        newpop.append(best)
        while len(newpop) < POP_SIZE:
            p1 = selection(pop)
            p2 = selection(pop)
            child = crossover(p1, p2)
            mutate(child, teachers_qs, subjects_qs, classrooms_qs)
            child.compute_fitness(teachers_map, classroom_map)
            newpop.append(child)
        pop = newpop
        current_best = max(pop, key=lambda c: c.fitness)
        if current_best.fitness > best.fitness:
            best = current_best
    TimetableSlot.objects.all().delete()
    for wk in range(1, weeks+1):
        for (d,p), (t_id,s_id,c_id) in best.assignments.items():
            TimetableSlot.objects.create(day=d, period=p, teacher_id=t_id, subject_id=s_id, classroom_id=c_id, week=wk)
    return
