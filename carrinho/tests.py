from decimal import Decimal

from django.contrib.sessions.backends.base import SessionBase
from django.test import SimpleTestCase, TestCase
from django.urls import reverse

from catalogo.models import Categoria, Produto
from .cart import add_product, get_cart


class CarrinhoUnitTests(SimpleTestCase):
    def test_get_cart_retorna_carrinho_vazio_quando_nao_existe_na_sessao(self):
        self.assertEqual(get_cart({}), {})

    def test_add_product_adiciona_produto_e_marca_sessao_como_modificada(self):
        session = SessionBase()

        add_product(session, 42)

        self.assertEqual(session['carrinho'], {'42': 1})
        self.assertTrue(session.modified)

    def test_add_product_incrementa_quantidade_existente(self):
        session = SessionBase()
        session['carrinho'] = {'42': 2}

        add_product(session, 42)

        self.assertEqual(session['carrinho'], {'42': 3})


class CarrinhoTests(TestCase):
    def setUp(self):
        categoria = Categoria.objects.create(nome='Eletrônicos')
        self.produto = Produto.objects.create(
            nome='Mouse',
            preco=Decimal('80.00'),
            estoque=3,
            categoria=categoria,
        )

    def test_adiciona_produto_ao_carrinho(self):
        response = self.client.post(
            reverse('carrinho:adicionar', args=[self.produto.pk]),
            {'next': reverse('catalogo:produto_lista')},
        )

        self.assertRedirects(response, reverse('catalogo:produto_lista'))
        self.assertEqual(self.client.session['carrinho'], {str(self.produto.pk): 1})

    def test_adicionar_novamente_incrementa_quantidade(self):
        url = reverse('carrinho:adicionar', args=[self.produto.pk])
        self.client.post(url)
        self.client.post(url)

        self.assertEqual(self.client.session['carrinho'], {str(self.produto.pk): 2})

    def test_nao_adiciona_produto_esgotado(self):
        self.produto.estoque = 0
        self.produto.save()

        self.client.post(reverse('carrinho:adicionar', args=[self.produto.pk]))

        self.assertNotIn('carrinho', self.client.session)

    def test_exibe_itens_e_total_do_carrinho(self):
        self.client.post(reverse('carrinho:adicionar', args=[self.produto.pk]))

        response = self.client.get(reverse('carrinho:detalhe'))

        self.assertContains(response, self.produto.nome)
        self.assertContains(response, 'R$ 80.00')
        self.assertContains(response, 'Finalizar compra')

    def test_produto_de_demonstracao_sem_imagem_exibe_foto_padrao_no_carrinho(self):
        produto = Produto.objects.create(
            nome='Garrafa térmica inox',
            preco=Decimal('59.90'),
            estoque=5,
            categoria=self.produto.categoria,
        )
        self.client.post(reverse('carrinho:adicionar', args=[produto.pk]))

        response = self.client.get(reverse('carrinho:detalhe'))

        self.assertContains(response, 'catalogo/products/garrafa-termica.jpg')
        self.assertNotContains(response, 'Sem imagem')

    def test_remove_produto_do_carrinho(self):
        self.client.post(reverse('carrinho:adicionar', args=[self.produto.pk]))

        response = self.client.post(
            reverse('carrinho:remover', args=[self.produto.pk]),
        )

        self.assertRedirects(response, reverse('carrinho:detalhe'))
        self.assertEqual(self.client.session.get('carrinho', {}), {})

    def test_remocao_exige_post(self):
        self.client.post(reverse('carrinho:adicionar', args=[self.produto.pk]))

        response = self.client.get(
            reverse('carrinho:remover', args=[self.produto.pk]),
        )

        self.assertEqual(response.status_code, 405)
        self.assertEqual(self.client.session['carrinho'], {str(self.produto.pk): 1})
