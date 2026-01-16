import grpc
from src.app.grpc.proto import purchase_service_pb2
from src.app.grpc.proto import purchase_service_pb2_grpc
from src.app.application.services.purchase_service import PurchaseService as PurchaseApplicationService
from src.app.infrastructure.db.session import SessionLocal
from src.app.web.dependencies import get_purchase_service


class PurchaseService(purchase_service_pb2_grpc.PurchaseServiceServicer):
    def __init__(self):
        self.db = SessionLocal()
        self.service = get_purchase_service(self.db)

    def CreatePurchase(self, request, context):
        try:
            from src.app.application.dto.purchase_dto import PurchaseCreateDTO

            dto = PurchaseCreateDTO(
                book_id=request.book_id,
                quantity=request.quantity
            )
            self.service.create_purchase(dto)
            return purchase_service_pb2.CreatePurchaseResponse()
        except Exception as e:
            context.set_code(grpc.StatusCode.INTERNAL)
            context.set_details(str(e))
            return purchase_service_pb2.CreatePurchaseResponse()

    def GetPurchases(self, request, context):
        try:
            purchases = self.service.get_all_purchases()
            return purchase_service_pb2.GetPurchasesResponse(
                purchases=[
                    purchase_service_pb2.Purchase(
                        book_title=p.book_title,
                        quantity=p.quantity,
                        total_price=p.total_price,
                        date=p.date.isoformat()
                    ) for p in purchases
                ]
            )
        except Exception as e:
            context.set_code(grpc.StatusCode.INTERNAL)
            context.set_details(str(e))
            return purchase_service_pb2.GetPurchasesResponse()