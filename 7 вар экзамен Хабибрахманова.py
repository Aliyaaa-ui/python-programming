import json

class Ticket:
    def __init__(self, ticket_id, status, priority, product,
                 agent_name, first_response_min, satisfaction_score):
        self.__ticket_id = ticket_id
        self.status = status
        self.priority = priority
        self.product = product
        self.agent_name = agent_name
        self.first_response_min = first_response_min
        self.satisfaction_score = satisfaction_score
    def get_id(self):
        return self.__ticket_id
    
def load_data(file):
    try:
        with open(file,"r",encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        print("Файл не найден")
        return[]
    except json.JSONDecodeError:
        print("Некорректный JSON")
        return[]

def make_tickets(data):
    tickets = []
    for item in data:
        tickets.append(Ticket(
            item["ticket_id"],
            item["status"],
            item["priority"],
            item["product"],
            item["agent_name"],
            item.get("first_response_min"),
            item.get("satisfaction_score"),
        ))
    return tickets

def count_tickets(tickets):
    by_status={}
    by_priority={}
    for t in tickets:
        by_status[t.status]=by_status.get(t.status,0)+1
        by_priority[t.priority]=by_priority.get(t.priority,0)+1
    return by_status,by_priority

def best_agent(tickets):
    totals={}
    counts={}
    for t in tickets:
        if t.satisfaction_score is not None:
            totals[t.agent_name]=totals.get(t.agent_name,0)+t.satisfaction_score
            counts[t.agent_name]=counts.get(t.agent_name,0)+1
    avg={}
    for a in totals:
        if counts[a]>=2:
            avg[a]=totals[a]/counts[a]
    if not avg:
        return None,0
    name,val=max(avg.items(),key=lambda x:x[1])
    return name,round(val,2)
def sla(tickets):
    limits={"Low": 720, "Medium": 360, "High": 120, "Critical": 30}
    result=[]
    for t in tickets:
        if t.first_response_min is not None:
            limit = limits.get(t.priority, 0)
            if t.first_response_min > limit:
                result.append({
                    "ticket_id": t.get_id(),
                    "excess": t.first_response_min - limit,
                })
    return result

def top_critical_product(tickets):
    counts = {}
    for t in tickets:
        if t.priority == "Critical":
            counts[t.product] = counts.get(t.product, 0) + 1
    if not counts:
        return None, 0
    name, total = max(counts.items(), key=lambda x: x[1])
    return name, total

def save_result(result, file):
    try:
        with open(file, "w", encoding="utf-8") as f:
            json.dump(result, f, ensure_ascii=False, indent=4)
    except OSError:
        print("ошибка записи")

def main():
    raw = load_data("V_7_data.json")
    tickets = make_tickets(raw)
    by_status, by_priority = count_tickets(tickets)
    result = {
        "by_status": by_status,
        "by_priority": by_priority,
        "best_agent": best_agent(tickets),
        "sla": sla(tickets),
        "top_critical_product": top_critical_product(tickets),
    }
    save_result(result, "result.json")
    print("готово")

if __name__ == "__main__":
    main()
