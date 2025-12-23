
import pulp as pl
import re
import random 

POPULATION_SIZE = 5   # ile osób w klasie
NO_POINTS = 100     # ilość punktów do rozdania 
NO_CLASS_TYPES = 2 # ilość przedmiotów
IS_SIGN = [[1 for i in range(NO_CLASS_TYPES)]for person in range(POPULATION_SIZE)] # czy dany osoba jest zapisana na dane zajęcia
NO_BLOCKS = [2 for i in range(NO_CLASS_TYPES)] # ile grup z danego przedmiotu 
BLOCK_SIZE = [[ 3 for j in range(NO_BLOCKS[ctype])] for ctype in range(NO_CLASS_TYPES)] # ile osób mieści się w danej grupie 
COLIDING = [ ] # które zajęcia ze sobą kolidują: format [((type1,block1)(type2,block2))]
points_left=[NO_POINTS for i in range(POPULATION_SIZE)] # ile punktów dana osoba może jeszcze rozdać
points_invested = [[[0 for BLOCK in range (NO_BLOCKS[TYPE])] for TYPE in range (NO_CLASS_TYPES) ]for person in range (POPULATION_SIZE)] # [student][type][block] ile punktów dana osoba dała na daną grupę

#========================================================================================================================================
# INIT

def quick_init(pop,points,no_class_types,no_blocks,block_size): #funkcja do inicjalizacji bez coliding, is_sign
    global POPULATION_SIZE
    global NO_POINTS
    global NO_CLASS_TYPES
    global IS_SIGN
    global NO_BLOCKS
    global BLOCK_SIZE
    global COLIDING
    global points_left
    global points_invested

    POPULATION_SIZE = pop
    NO_POINTS = points
    NO_CLASS_TYPES = no_class_types
    NO_BLOCKS =no_blocks
    BLOCK_SIZE=block_size
    COLIDING=[]
    IS_SIGN = [[1 for i in range(NO_CLASS_TYPES)]for person in range(POPULATION_SIZE)]
    points_left=[NO_POINTS for i in range(POPULATION_SIZE)] # ile punktów dana osoba może jeszcze rozdać
    points_invested = [[[0 for BLOCK in range (NO_BLOCKS[TYPE])] for TYPE in range (NO_CLASS_TYPES) ]for person in range (POPULATION_SIZE)]

def init(pop=5,points=10,no_class_types=2,no_blocks=[2,2],block_size=[[2,2],[2,2]],coliding=[],is_sign=[[1 for i in range(2)] for j in range(5)]):

    global POPULATION_SIZE
    global NO_POINTS
    global NO_CLASS_TYPES
    global IS_SIGN
    global NO_BLOCKS
    global BLOCK_SIZE
    global COLIDING
    global points_left
    global points_invested
     
    if len(no_blocks) != no_class_types: # test no_blocks
        return -1 
    for ctype in range(no_class_types):
        if len(block_size[ctype])!=no_blocks[ctype]:
            return -1

    if len(is_sign) != pop: #is_sign
        return -1
    for s in is_sign:
        if len(s)!=no_class_types:
            return -1
        for k in s:
            if not (k==0 or k==1):
                return -1


    for c in coliding: #coliding
        if type(c)!= tuple:
            return -1 
        if not(type(c[0])==tuple and type(c[1])==tuple):
            return -1
        if c[0][0]>=no_class_types or c[1][0]>=no_class_types:
            return -1 
        if c[0][1]>=block_size[c[0][0]] or c[1][1]>=block_size[c[1][0]]:
            return -1 

    POPULATION_SIZE = pop
    NO_POINTS = points
    NO_BLOCKS=no_blocks
    NO_CLASS_TYPES = no_class_types
    BLOCK_SIZE=block_size
    COLIDING=coliding
    IS_SIGN =is_sign
    points_left=[NO_POINTS for i in range(POPULATION_SIZE)] # ile punktów dana osoba może jeszcze rozdać
    points_invested = [[[0 for BLOCK in range (NO_BLOCKS[TYPE])] for TYPE in range (NO_CLASS_TYPES) ]for person in range (POPULATION_SIZE)] # [student][type][block] ile punktów dana osoba dała na daną grupę
    return 1


#========================================================================================================================================

#========================================================================================================================================
#UTILITY

def add_coliding(a,b): # (t1,b1),(t2,b2)
    global COLIDING
    COLIDING.append(((a[0],a[1]),(b[0],b[1])))

def invest_points(person,ctype,block,amount): # rozdawanie punktów
    global points_left
    global NO_BLOCKS
    global NO_CLASS_TYPES
    global points_invested 
    global picks
    global POPULATION_SIZE

    if person>=POPULATION_SIZE or ctype>=NO_CLASS_TYPES  or NO_BLOCKS[ctype]<=block or points_left[person]< amount:
        return
    points_invested[person][ctype][block]+=amount
    points_left[person]-=amount
    return

def remove_points(person,ctype,block,amount): # zabieranie punktów
    global points_left
    global NO_BLOCKS
    global NO_CLASS_TYPES
    global points_invested 
    global picks
    global POPULATION_SIZE

    if person>=POPULATION_SIZE  or ctype>=NO_CLASS_TYPES or NO_BLOCKS[ctype]<=block or points_invested[person][ctype][block]>= amount:
        return
    points_invested[person][ctype][block]-=amount
    points_left[person]+=amount
    return

def random_invest(person):
    global points_left
    while points_left[person]!=0:
        t = random.randint(0,NO_CLASS_TYPES-1)
        b = random.randint(0,NO_BLOCKS[t]-1)
        v = random.randint(1,points_left[person])
        invest_points(person,t,b,v)

 
def get_ptg(name): # konwersja pN1|tN2|bN3 na tablice [N1,N2,N3]
    name=re.split('t|p|b', name)
    name.pop(0)
    for k in range(len(name)-1):
        name[k]=name[k][:-1]
        
    name=list(map(int,name))
    #print(name)
    return name

def get_person_max_score(person):
    global points_invested
    global NO_CLASS_TYPES
    score =0
    for ctype in range(NO_CLASS_TYPES):
        if IS_SIGN[person][ctype]==1:
            score+= max(points_invested[person][ctype])
    return score

def get_person_score(person,model):
    global IS_SIGN
    global points_invested
    score=0
    for v in schedule.variables():
        if v.name!="min" and v.name!="max":
            if v.varValue==1:
                name = get_ptg(v.name)
                p=name[0]
                t=name[1]
                g=name[2]
                if p==person:
                    if IS_SIGN[p][t]==1:
                        score+=points_invested[p][t][g]
    return score
            
def sign_in(person,ctype):
    global IS_SIGN
    IS_SIGN[person][ctype]=1

def sign_out(person,ctype):
    global IS_SIGN
    IS_SIGN[person][ctype]=0


def draw_table(model):
    global POPULATION_SIZE
    global NO_CLASS_TYPES
    groups=[[-1 for j in range(NO_CLASS_TYPES) ]for person in range(POPULATION_SIZE)]
    for v in schedule.variables():
        if v.varValue==1:
            name = get_ptg(v.name)
            p=name[0]
            t=name[1]
            g=name[2]
            groups[p][t]=g
    print("\n  | ",end="")
    for i in range(0,POPULATION_SIZE):
        print(i, end=" | ")
    print("\n")
    for j in range(0,NO_CLASS_TYPES):
        print(j, end=" | ")
        for i in range(0,POPULATION_SIZE):
            if i>=10:
                print(" ",end="")
            print(groups[i][j], end=" | ")
           

        print("\n")

#========================================================================================================================================

#========================================================================================================================================
#MODEL
 
def solve():    # tworzenie modelu i rozwiązanie go 
    global points_invested
    global NO_BLOCKS
    global POPULATION_SIZE
    global IS_SIGN
    global NO_CLASS_TYPES
    global BLOCK_SIZE
    global COLIDING
    alpha = 3*NO_POINTS/POPULATION_SIZE  # stała odchylenia 
    variables=[]
    picks = [[[] for TYPE in range (NO_CLASS_TYPES) ]for person in range (POPULATION_SIZE)]  # [student][type][block]

    # stworzenie tablicy zmiennych - czy dany wybór jest uwzględniony w ostatecznym wyniku
    for person in range(POPULATION_SIZE):   
        for ctype in range(NO_CLASS_TYPES):
            for block in range(NO_BLOCKS[ctype]):
                name = str( "p"+str(person) + "|t"+ str(ctype) +"|b"+ str(block) )
                x = pl.LpVariable(name,lowBound=0, upBound = 1, cat='Integer')      
                x.setInitialValue(0)    
                variables.append(x)                                     
                picks[person][ctype].append(x)


    # tworzenie tablicy parametrów - ilości punktów rozdanych dla danej grupy przez osoby
    parameters=[]       
    for person in range(POPULATION_SIZE):
        for ctype in range(NO_CLASS_TYPES):
            for block in range(NO_BLOCKS[ctype]):
                parameters.append(points_invested[person][ctype][block])

    # funkcja do maksymalizacji - kombinacja liniowa ilości punktów i czy dany wybór jest uwzględniony minus odchylenie standardowe
    sum = pl.LpAffineExpression([(variables[i],parameters[i]) for i in range(len(variables))]) 
    person_sum = [0 for i in range(POPULATION_SIZE)]
    avg=0
    print(type(person_sum[0]))
    for person in range(POPULATION_SIZE):
        for ctype in range(NO_CLASS_TYPES):
            for block in range(NO_BLOCKS[ctype]):
                person_sum[person]+=picks[person][ctype][block]*points_invested[person][ctype][block]
    minv = pl.LpVariable('min',lowBound=0,upBound=NO_POINTS,cat="Integer")
    maxv = pl.LpVariable('max',lowBound=0,upBound=NO_POINTS,cat="Integer")

    print(type(minv))
    model = pl.LpProblem("schedule",pl.LpMaximize)
    model += sum- alpha*(maxv-minv), "fitness"


    #ograniczenia:    

    #każda osoba musi być w 1 grupie z przedmiotu na który jest zapisana i nie może być na przedmiocie na który nie jest zapisana 
    for person in range(POPULATION_SIZE):
        for ctype in range(NO_CLASS_TYPES):
            sum = pl.lpSum([picks[person][ctype][el] for el in range(len(picks[person][ctype]))])
            if IS_SIGN[person][ctype]:
                model += sum ==1
            else:
                model += sum == 0

    #ilość osób w grupie jest conajwyżej rozmiar grupy
    for ctype in range(NO_CLASS_TYPES):    # dla każdego przedmiotu 
        for block in range(NO_BLOCKS[ctype]):   #dla każdej grupy
            sum = pl.lpSum([ picks[person][ctype][block] for person in range(POPULATION_SIZE)]) #suma zapisanych osob
            model += sum <= BLOCK_SIZE[ctype][block]

    # nikt nie może mieć zajęc w tym samym czasie
    for pair in COLIDING:
        for person in range(POPULATION_SIZE):
            sum = pl.lpSum(picks[person][pair[0][0]][pair[0][1]]+picks[person][pair[1][0]][pair[1][1]]) 
            model += sum <= 1

    # minimalna wartość jest mniejsza od wszystkich person_sum i wartość maksymalna jest większa
    for person in range(POPULATION_SIZE):
        model += minv <= person_sum[person]
        model += maxv >= person_sum[person]


    print(model)
    model.solve()
    if pl.LpStatus[model.status]== 'Optimal':
        return model
    else:
        print("NO SOLUTION")
        exit()
#========================================================================================================================================

#main 

print(quick_init(27,100,7,[3,3,3,3,3,3,3],[[18,5,4],[9,9,9],[9,9,9],[9,9,9],[9,9,9],[9,9,9],[9,9,9]]))




for p in range(POPULATION_SIZE):
    random_invest(p)

sign_out(0,2)
sign_out(1,2)

add_coliding((0,0),(1,1))
schedule = solve()
'''
for v in schedule.variables():
    if v.varValue == 1:
        print(v.name, "=", v.varValue)
'''
for v in schedule.variables():
    if v.name == "max":
        print(v.name, "=", v.varValue)
    if v.name == "min":
        print(v.name, "=", v.varValue)
#print(points_invested,end="\n\n")
scores=[]
max_scores=[]
for person in range(POPULATION_SIZE):
    scores.append(get_person_score(person,schedule))
    max_scores.append(get_person_max_score(person))

print(max_scores)
print(scores)
diff =[]
for i in range(POPULATION_SIZE):
    diff.append(max_scores[i]-scores[i])
print(diff)
draw_table(schedule)

#print(schedule.variables())
