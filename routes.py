from fastapi import FastAPI , Request , HTTPException
from pydantic import BaseModel , Field
from enum import Enum


tickets = []


class  Priority(Enum):
    HIGH = "HIGH"
    MEDIUM = "MEDIUM"
    LOW = "LOW"

class  Status(Enum):
    OPEN = "OPEN"
    CLOSE = "CLOSE"
    IN_PROGRESS = "IN_PROGRESS"


class TicketModel(BaseModel):
    custumer_name : str 
    title : str 
    description :  str = Field(min_length=5)
    priority : Priority


app = FastAPI()

@app.middleware('http')
async def log_requests(request : Request , call_next):
    http_method = request.method
    resp = await call_next(request)
    print(http_method)
    return resp


@app.get("/tickets/summary" , status_code=200)
def get_summary():
        total_progress = [c for c in tickets if c["status"] == "IN_PROGRESS" ]
        total_close = [c for c in tickets if c["status"] == "CLOSE" ]
        total_high_pri = [c for c in tickets if c["priority"] == "HIGH" ]
        total_open = [c for c in tickets if c["status"] == "OPEN" ]

        return {
            "total" : len(tickets),
            "in_progress" : len(total_progress),
            "closed" : len(total_close),
            "open" : len(total_open) , 
            "high_priority_active" : len( total_high_pri)

     }
    



@app.post("/ticket" , status_code=201)
def create_ticket(ticket : TicketModel):
    try : 

        new_id = max((t["id"] for t in tickets),default=0) +1
        new_ticket = {
            "id" : new_id,
            "custumer_name" : ticket.custumer_name,
            "title" : ticket.title,
            "description" : ticket.description,
            "priority" : ticket.priority,
            "status" : "OPEN"
        }
        tickets.append(new_ticket)
        return new_ticket
    except HTTPException:
        raise HTTPException(status_code=422, detail="problem with the provided data")
    


@app.get("/ticket" , status_code=200)
def get_ticket(status : Status | None = None, priority : Priority | None = None):

    try : 
        if status != None and priority != None:
         return [c for c in tickets if c["status"] ==status and c["priority"] ==priority]
        elif status != None and priority == None:
           return [c for c in tickets if c["status"] ==status]
        elif status == None and priority != None:
           return [c for c in tickets if c["priority"] ==priority]
        elif  status != None and priority != None:
           return tickets
    except HTTPException:
        raise HTTPException(status_code=404, detail="not found")
    


@app.get("/ticket/{ticket_id}" , status_code=200)
def get_ticket_by_id(ticket_id : int):
        ticket = [c for c in tickets if c["id"] == ticket_id]
        if not ticket:
             raise HTTPException(status_code=404, detail="not found")
        return ticket[0]
    


@app.patch("/ticket/{ticket_id}/status" , status_code=201)
def get_ticket_by_id_and_status(ticket_id : int , status : Status):

        if status == "OPEN":
            raise HTTPException(status_code=409, detail="not allowed")
        for sta in tickets:
             if sta["id"] == ticket_id:
                 if sta["status"] == "CLOSE":
                     raise HTTPException(status_code=409, detail="not allowed")
                 sta["status"] = status
                 break
        return "updated"



@app.delete("/tickets/{ticket_id}" , status_code=200)
def delete_by_id(ticket_id : int):
    try : 
        index_to_del =0
        for ti in tickets:
            if ti["id"] == ticket_id:
                if ti["status"] != "CLOSE":
                    raise HTTPException(status_code=409, detail="not allowed")
                break
            index_to_del +=1        
        tickets.pop(index_to_del)
        return "deleted"
    except  HTTPException:
         raise  HTTPException(status_code=404, detail="not allowed")

    

