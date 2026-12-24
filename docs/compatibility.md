# Compatibilidade

O app é desenvolvido para o Frappe e o ERPNext v16. Não há suporte a versões anteriores.

## Sites em operação

O ideal é instalar o app junto com a implantação do ERPNext, antes dos primeiros lançamentos. É só essa situação que o CI verifica: um site novo.

Num site que já opera na v16, o app pode ser instalado, mas não converte o que existe. Teste antes numa cópia do site.

| O que já existe                                          | O que acontece na instalação                                                                                                                         |
| -------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------- |
| Lançamentos e documentos enviados                        | Não mudam                                                                                                                                            |
| Contas e modelos de ISS das empresas                     | Não são criados nem trocados: [confira as contas](company-defaults.md#empresas-ja-cadastradas) e [os impostos](iss-taxes.md#empresas-ja-cadastradas) |
| Imposto padrão das empresas sem lançamentos              | Os modelos `Brazil …` [deixam de ser padrão](iss-taxes.md#empresas-ja-cadastradas)                                                                   |
| Arredondamento, modelo de endereço e impressão da fatura | Trocados uma vez, só se ainda estiverem como o ERPNext os deixou; veja [provisionamento](provisioning.md#quando-os-manifestos-sao-aplicados)         |
| Clientes, fornecedores e endereços                       | Não mudam, mas são validados na próxima vez que forem salvos                                                                                         |

## Versões verificadas

O CI instala o app num site novo e roda todos os testes com estas versões:

| Componente          | Versão                                                        |
| ------------------- | ------------------------------------------------------------- |
| Frappe              | v16.66.0                                                      |
| ERPNext             | v16.63.0                                                      |
| Python              | 3.14                                                          |
| MariaDB             | 11.8                                                          |
| erpbrasil.base      | `>=2.5.1,<2.6.0` (dependência Python para Inscrição Estadual) |
| frappe-provisioning | `>=0.6,<0.7` (dependência Python); app coordenador em v0.6.0  |

Uma execução semanal repete a verificação com a ponta das branches `version-16` do Frappe e do ERPNext. Os detalhes estão em [automação](automation.md).

## Banco de dados

MariaDB. A aplicação dos manifestos usa o lock de execução do frappe-provisioning, que exige MariaDB. Veja [provisionamento](provisioning.md).

## frappe-provisioning

| Modo                                            | Suporte                                                                                                                  |
| ----------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------ |
| Só como dependência Python (embutido)           | Sim. É o modo padrão: `bench setup requirements` instala o pacote.                                                       |
| Também instalado como app coordenador           | Sim, com a versão do app dentro da faixa acima.                                                                          |
| Registro de dono (`provisioning_state_backend`) | Sim, com o app coordenador instalado. Campos existentes sem dono precisam de [adoção](provisioning.md#registro-de-dono). |

Antes da 1.0, uma versão minor do frappe-provisioning pode quebrar compatibilidade. Por isso a faixa termina na próxima minor e é ampliada só depois de testada.
