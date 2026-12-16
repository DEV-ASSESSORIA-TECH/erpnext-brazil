# Compatibilidade

O app é desenvolvido para o Frappe e o ERPNext v16. Não há suporte a versões anteriores: o app é instalado junto com a implantação do ERPNext, não no meio da operação.

## Versões verificadas

O CI instala o app num site novo e roda todos os testes com estas versões:

| Componente          | Versão                                                       |
| ------------------- | ------------------------------------------------------------ |
| Frappe              | v16.66.0                                                     |
| ERPNext             | v16.63.0                                                     |
| Python              | 3.14                                                         |
| MariaDB             | 11.8                                                         |
| frappe-provisioning | `>=0.6,<0.7` (dependência Python); app coordenador em v0.6.0 |

Uma execução semanal repete a verificação com a ponta das branches `version-16` do Frappe e do ERPNext. Os detalhes estão em [automação](automation.md).

## Banco de dados

Só MariaDB. A aplicação dos manifestos usa o lock de execução do frappe-provisioning, que depende do MariaDB; num site PostgreSQL, a instalação falha. Veja [provisionamento](provisioning.md).

## frappe-provisioning

| Modo                                            | Suporte                                                                                                                  |
| ----------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------ |
| Só como dependência Python (embutido)           | Sim. É o modo padrão: `bench setup requirements` instala o pacote.                                                       |
| Também instalado como app coordenador           | Sim, com a versão do app dentro da faixa acima.                                                                          |
| Registro de dono (`provisioning_state_backend`) | Sim, com o app coordenador instalado. Campos existentes sem dono precisam de [adoção](provisioning.md#registro-de-dono). |

Antes da 1.0, uma versão minor do frappe-provisioning pode quebrar compatibilidade. Por isso a faixa termina na próxima minor e é ampliada só depois de testada.
