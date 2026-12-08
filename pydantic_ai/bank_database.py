CUSTOMERS = {123: "Fermi Enrico", 321: "De Paperoni Paperone"}
REFUND_STATUS = {123: True, 321: False}
BALANCE = {123: 123000.00, 321: 32100000000.05}
BALANCE_PENDING = {123: -3000.00, 321: -0.05}


class DatabaseConn:
    async def customer_name(self, id: int):
       
        name = CUSTOMERS.get(id, None)
        print(f"=======> CUSTOMER NAME: {id} ==> {name}")
        return name

    async def refund_status(self, id: int):
        status = REFUND_STATUS.get(id, False)
        print(f"=======> REFUND STATUS: {id} ==> {status}")
        return status

    async def customer_balance(self, id: int, include_pending: bool):
        balance = BALANCE.get(id, False) + (
            (1 if include_pending else 0) * BALANCE_PENDING.get(id)
        )
        print(f"=======> BALANCE: {id} ==> {balance}")
        return balance
